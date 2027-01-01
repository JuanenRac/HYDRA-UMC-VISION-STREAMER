# =============================================================================
# HYDRA-UMC-VISION-STREAMER - tests/test_lost_camera.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""What happens when a camera, a child program, a disk or the clock fails: no frozen picture that looks live, no process that cannot end,
no "written" that was not, no password shown and no password kept in the files of the repository."""
from __future__ import annotations

import json
import re
import signal
import sys
import threading
import time
import types
from pathlib import Path

import pytest

import hydra_umc_vision_streamer.mjpeg_server as mjpeg
from hydra_umc_vision_streamer.capture_tuning import CaptureTuning, parse_capture_tuning
from hydra_umc_vision_streamer.config import ConfigError, load_cameras, redact_credentials
from hydra_umc_vision_streamer.mjpeg_server import Frame, MjpegCaptureSource
from hydra_umc_vision_streamer.publisher import FeedPublisher
from hydra_umc_vision_streamer.recorder import RingRecorder, parse_recording_config

ROOT = Path(__file__).resolve().parent.parent


def _source_with_one_frame() -> MjpegCaptureSource:
    source = MjpegCaptureSource("0", 640, 480, 30)
    source.frames_captured = 1
    source.last_frame_time = time.monotonic()
    source._buffer.push(Frame(b"jpeg", 1, "session", time.time(), source.last_frame_time))
    return source


# ------------------------------------------------------------------------------------------------------------- the capture


def test_a_stopped_capture_never_hands_out_the_same_frame_again() -> None:
    source = _source_with_one_frame()
    source._stop.set()
    assert source.wait_for_frame(0, timeout=1).frame_id == 1
    assert source.wait_for_frame(1, timeout=1) is None


def test_a_capture_thread_that_dies_gives_the_camera_up(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "cv2", types.SimpleNamespace())

    class Broken:
        def read(self):
            raise RuntimeError("driver fault")

        def release(self):
            pass

    source = MjpegCaptureSource("0", 640, 480, 30)
    source._cap = Broken()
    source._capture_loop()
    assert source.gave_up.is_set() and source._stop.is_set() and "RuntimeError" in source.last_error


def test_the_waits_of_an_ip_camera_are_given_to_the_call_that_opens_it(monkeypatch: pytest.MonkeyPatch) -> None:
    opened: list[tuple] = []

    class Capture:
        def isOpened(self):  # noqa: N802 - OpenCV name
            return True

        def set(self, prop, value):
            raise AssertionError("an IP camera is tuned when it is opened, not afterwards")

    def video_capture(*args):
        opened.append(args)
        return Capture()

    fake = types.SimpleNamespace(VideoCapture=video_capture, CAP_FFMPEG=1900, CAP_V4L2=200, CAP_ANY=0, CAP_PROP_OPEN_TIMEOUT_MSEC=53, CAP_PROP_READ_TIMEOUT_MSEC=54)
    monkeypatch.setitem(sys.modules, "cv2", fake)
    MjpegCaptureSource("rtsp://camera/1", 640, 480, 30, tuning=CaptureTuning(rtsp_open_timeout_ms=1500, rtsp_read_timeout_ms=2500))._open_capture()
    assert opened == [("rtsp://camera/1", 1900, [53, 1500, 54, 2500])]


def test_an_old_frame_is_not_what_the_camera_sees() -> None:
    source = _source_with_one_frame()
    assert source.is_stale() is False
    source.last_frame_time = time.monotonic() - 3600
    assert source.is_stale() is True
    assert parse_capture_tuning({"maxFrameAgeMs": 250}).max_frame_age_ms == 250


def _get(handler_class, path: str) -> tuple[int, bytes]:
    sent: dict = {"body": b""}
    handler = handler_class.__new__(handler_class)
    handler.path = path
    handler.headers = {}
    handler.client_address = ("127.0.0.1", 0)
    handler.send_response = lambda status, *a: sent.update(status=status)
    handler.send_header = lambda *a: None
    handler.end_headers = lambda: None
    handler.wfile = types.SimpleNamespace(write=lambda data: sent.update(body=sent["body"] + data))
    handler.do_GET()
    return sent["status"], sent["body"]


def test_latest_and_snapshot_refuse_an_old_frame() -> None:
    source = _source_with_one_frame()
    one = mjpeg.make_handler(source)
    many = mjpeg.make_multi_handler({"door": source}, snapshot_max_skew_ms=100)
    assert _get(one, "/latest.jpg")[0] == 200
    source.last_frame_time = time.monotonic() - 3600
    assert _get(one, "/latest.jpg")[0] == 503
    status, body = _get(one, "/latest.json")
    assert status == 503 and json.loads(body) == {"available": False}
    status, body = _get(many, "/snapshot.json")
    assert status == 503 and json.loads(body)["complete"] is False


def test_sigterm_ends_the_server_in_order() -> None:
    ended = threading.Event()
    server = types.SimpleNamespace(shutdown=ended.set)
    restore = mjpeg._stop_on_sigterm(server)  # type: ignore[arg-type]
    try:
        signal.raise_signal(signal.SIGTERM)
        assert ended.wait(5)
    finally:
        restore()


# ------------------------------------------------------------------------------------------------------------ the publisher


def test_stopping_does_not_wait_on_a_child_that_does_not_read() -> None:
    """The feeding thread is blocked in write(): closing the input first would wait for it for ever."""
    ended = threading.Event()
    writing = threading.Event()
    lock = threading.Lock()

    class Input:
        closed = False

        def write(self, data):
            with lock:
                writing.set()
                ended.wait()
                raise BrokenPipeError

        def flush(self):
            pass

        def close(self):
            with lock:
                self.closed = True

    class Child:
        stdin = Input()
        stderr = None

        def poll(self):
            return 1 if ended.is_set() else None

        def terminate(self):
            ended.set()

        kill = terminate

        def wait(self, timeout=None):
            if not ended.wait(timeout):
                raise TimeoutError

    class Source:
        fps = 30

        def wait_for_frame(self, last_seen, timeout=2.0):
            return Frame(b"jpeg", last_seen + 1, "s", 0.0)

    config = types.SimpleNamespace(codec="h264", gst_launch=("gst",), api=None)
    publisher = FeedPublisher("cam", Source(), config)  # type: ignore[arg-type]
    publisher._proc = Child()
    feeder = threading.Thread(target=publisher._feed, args=(publisher._proc,), daemon=True)
    publisher._thread = feeder
    feeder.start()
    assert writing.wait(5)
    stopper = threading.Thread(target=publisher.stop, daemon=True)
    stopper.start()
    stopper.join(10)
    alive = stopper.is_alive()
    ended.set()
    assert not alive


# ------------------------------------------------------------------------------------------------------------- the recorder


def _recorder(tmp_path: Path, **more) -> RingRecorder:
    block = {"enabled": True, "seconds": 2, "maxBytes": 1024 * 1024, "postSeconds": 0, "outDir": "out", "minGapSeconds": 30}
    clocks = {key: more.pop(key) for key in ("clock", "wall_clock", "schedule") if key in more}
    return RingRecorder("cam", parse_recording_config({**block, **more}, tmp_path), **clocks)


def _frame(number: int, wall: float, arrived: float) -> Frame:
    return Frame(b"x" * 10, number, "s", wall, arrived)


def test_a_write_that_fails_is_not_reported_as_written(tmp_path: Path) -> None:
    (tmp_path / "out").write_text("a file where the folder should be", encoding="utf-8")
    recorder = _recorder(tmp_path)
    recorder.add(_frame(1, 1000.0, 1.0))
    first = recorder.trigger("stop")
    assert first["accepted"] is False and first["detail"].startswith("cannot write") and first["incident"] is None
    (tmp_path / "out").unlink()
    assert recorder.trigger("stop again")["accepted"] is True  # the failed one did not start the gap


def test_the_route_answers_507_when_the_incident_cannot_be_written(tmp_path: Path) -> None:
    import io

    (tmp_path / "out").write_text("x", encoding="utf-8")
    recorder = _recorder(tmp_path)
    recorder.add(_frame(1, 1000.0, 1.0))
    handler_class = mjpeg.make_handler(_source_with_one_frame(), recorder=recorder)
    sent: dict = {"body": b""}
    handler = handler_class.__new__(handler_class)
    body = json.dumps({"reason": "stop"}).encode()
    handler.path = "/record/trigger"
    handler.headers = {"Content-Length": str(len(body))}
    handler.client_address = ("127.0.0.1", 0)
    handler.rfile = io.BytesIO(body)
    handler.send_response = lambda status, *a: sent.update(status=status)
    handler.send_header = lambda *a: None
    handler.end_headers = lambda: None
    handler.wfile = types.SimpleNamespace(write=lambda data: sent.update(body=sent["body"] + data))
    handler.do_POST()
    assert sent["status"] == 507 and json.loads(sent["body"])["accepted"] is False


def test_a_change_of_the_time_neither_refuses_nor_empties_nor_prunes_the_newest(tmp_path: Path) -> None:
    wall = [100_000.0]
    steady = [50.0]
    recorder = _recorder(tmp_path, clock=lambda: steady[0], wall_clock=lambda: wall[0], maxIncidents=1, minGapSeconds=10)
    recorder.add(_frame(1, wall[0], steady[0]))
    first = recorder.trigger("first")
    wall[0] -= 3600  # the time is set back an hour
    steady[0] += 11
    recorder.add(_frame(2, wall[0], steady[0] - 10))
    second = recorder.trigger("second")
    assert first["accepted"] and second["accepted"]
    assert [i["reason"] for i in recorder.list_incidents()] == ["second"]
    wall[0] += 7200  # and forward: the ring keeps what arrived in its last seconds
    recorder.add(_frame(3, wall[0], steady[0] - 9.5))
    assert recorder.status()["ringFrames"] == 3  # arrivals at 50, 51 and 51.5: all inside the two seconds


def test_the_numbering_goes_on_after_a_restart(tmp_path: Path) -> None:
    recorder = _recorder(tmp_path, maxIncidents=1, minGapSeconds=0, wall_clock=lambda: 100_000.0)
    recorder.add(_frame(1, 1.0, 1.0))
    recorder.trigger("before")
    again = _recorder(tmp_path, maxIncidents=1, minGapSeconds=0, wall_clock=lambda: 1_000.0)
    again.add(_frame(1, 1.0, 1.0))
    again.trigger("after")
    assert [i["reason"] for i in again.list_incidents()] == ["after"]


# ---------------------------------------------------------------------------------------------------- passwords in addresses


@pytest.mark.parametrize("text, secret", [
    ("rtsp://{}:{}@10.0.0.2/1".format("admin", "ab/cdEF"), "cdEF"),
    ("rtsp://{}:{}@10.0.0.2:554/11".format("admin", "p@ss/w@rd"), "w@rd"),
    ("rtsp://10.0.0.2:554/user=admin_password=Zq9xK_channel=1_stream=0.sdp", "Zq9xK"),
    ("rtsp://10.0.0.2:554/live?user=admin&pwd=Zq9xK", "Zq9xK"),
    ("10.0.0.2:554/cam?password=Zq_9x", "Zq_9x"),
])
def test_no_shape_of_password_is_shown(text: str, secret: str) -> None:
    assert secret not in redact_credentials(text)


def test_a_repeated_camera_is_reported_without_its_password(tmp_path: Path) -> None:
    camera = {"source_type": "ip", "host": "10.0.0.2", "rtsp_path": "/user=admin_password=Zq9xK_channel=1", "width": 640, "height": 480, "fps": 15, "format": "H264"}
    path = tmp_path / "cameras.json"
    path.write_text(json.dumps([{**camera, "name": "a"}, {**camera, "name": "b"}]), encoding="utf-8")
    with pytest.raises(ConfigError) as caught:
        load_cameras(path)
    assert "Zq9xK" not in str(caught.value)
    path.write_text(json.dumps([{**camera, "name": "a"}]), encoding="utf-8")
    assert "Zq9xK" not in load_cameras(path)[0].display_target()


# the made-up "user:password" pairs the documentation and the tests may carry; anything else is taken for a real one
EXAMPLE_LOGINS = frozenset({
    "***", "admin:example-pass", "admin:hunter2", "admin:p%40ss%3Aword%2F1", "admin:p@ss", "admin:s3cret", "admin:secret", "u:p%40ss%3Aword",
    "u:p", "user:pass", "user:pw", "usuario:contraseña", "utente:password", "utilisateur:motdepasse", "用户名:密码",
})
LOGIN = re.compile(r"rtsp://([^\s`'\"<>/]+)@")


def test_no_camera_password_is_written_in_the_repository() -> None:
    found = []
    for path in ROOT.rglob("*"):
        parts = path.relative_to(ROOT).parts
        if not path.is_file() or path.suffix not in {".md", ".py", ".json", ".yml", ".yaml", ".toml", ".sh", ".bat", ".service", ".example", ".svg"}:
            continue
        if any(part.startswith(".") and part != ".github" or part in {"build", "dist", "venv", "node_modules"} for part in parts):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if any(login not in EXAMPLE_LOGINS and "{" not in login for login in LOGIN.findall(line)):
                found.append(f"{'/'.join(parts)}:{number}")  # the place only: the value is never repeated
    assert found == []


# -------------------------------------------------------------------------------------------------- the unit and the README


def test_the_unit_keeps_the_address_out_of_the_process_list_and_can_write_incidents() -> None:
    unit = (ROOT / "systemd" / "hydra-umc-vision-streamer@.service").read_text(encoding="utf-8")
    start = next(line for line in unit.splitlines() if line.startswith("ExecStart="))
    assert "--device-env DEVICE" in start and '--device "$DEVICE"' not in start and "$EXTRA_OPTIONS" in start
    assert "StateDirectory=hydra-umc-vision-streamer/%i" in unit


def test_the_serve_commands_of_every_readme_parse() -> None:
    from hydra_umc_vision_streamer.main import _build_parser

    checked = 0
    for readme in ROOT.glob("README*.md"):
        for line in readme.read_text(encoding="utf-8").splitlines():
            if line.startswith("./run.sh stream "):
                arguments = line.split("#")[0].split()[1:]
                if all(a[:1] not in "<[" for a in arguments):
                    _build_parser().parse_args(arguments)
                    checked += 1
    assert checked >= 8
