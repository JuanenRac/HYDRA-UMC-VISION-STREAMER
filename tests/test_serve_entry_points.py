# =============================================================================
# HYDRA-UMC-VISION-STREAMER - tests/test_serve_entry_points.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The blocking entry points at their failure edges: a camera lost for good stops the process with an error, a camera that cannot be opened leaves none
running, a busy server answers the surplus client and survives a client that is already gone, and a probe of a device that opens but gives no frame."""
from __future__ import annotations

import socket
import sys
import threading
import types
from typing import Any

import pytest

from hydra_umc_vision_streamer import mjpeg_server as ms
from hydra_umc_vision_streamer.mjpeg_server import BoundedThreadingHTTPServer, CameraUnavailableError, discover_usb_devices


class _Source:
    """Stands in for a capture source: no camera, it only records how it was started and stopped."""

    instances: list[_Source] = []

    def __init__(self, device: str = "", width: int = 0, height: int = 0, fps: int = 0, tuning: Any = None) -> None:
        self.device = device
        self.display_device = f"device {device}"
        self.gave_up = threading.Event()
        self.last_error = ""
        self.recorder: Any = None
        self.started = self.stopped = False
        self.fail_to_start = device == "broken"
        if device == "lost":
            self.last_error = "camera lost for good"
        _Source.instances.append(self)

    def start(self) -> None:
        if self.fail_to_start:
            raise CameraUnavailableError("cannot open broken")
        self.started = True
        if self.device in ("lost", "silent"):
            self.gave_up.set()

    def stop(self) -> None:
        self.stopped = True


class _Closable:
    def __init__(self) -> None:
        self.stopped = self.flushed = False

    def stop(self) -> None:
        self.stopped = True

    def flush(self) -> None:
        self.flushed = True


@pytest.fixture(autouse=True)
def _fake_source(monkeypatch: pytest.MonkeyPatch) -> None:
    _Source.instances = []
    monkeypatch.setattr(ms, "MjpegCaptureSource", _Source)


def test_a_camera_lost_for_good_stops_all_of_them_and_raises_with_the_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    recorder, publisher = _Closable(), _Closable()
    monkeypatch.setattr(ms, "_recorder_for", lambda name, recording: recorder)
    monkeypatch.setattr(ms, "_publisher_for", lambda name, source, publishing: publisher)
    cameras = {"front": ("ok", 640, 480, 15), "back": ("lost", 640, 480, 15)}
    with pytest.raises(CameraUnavailableError, match="camera lost for good"):
        ms.serve_cameras(cameras, "127.0.0.1", 0)
    assert all(s.stopped for s in _Source.instances)
    assert recorder.flushed and publisher.stopped


def test_a_camera_lost_without_a_reason_is_named_by_its_device() -> None:
    with pytest.raises(CameraUnavailableError, match="gave up reconnecting to device silent"):
        ms.serve_cameras({"only": ("silent", 640, 480, 15)}, "127.0.0.1", 0)


def test_when_the_second_camera_cannot_be_opened_the_first_is_not_left_running() -> None:
    with pytest.raises(CameraUnavailableError, match="cannot open broken"):
        ms.serve_cameras({"a": ("ok", 640, 480, 15), "b": ("broken", 640, 480, 15)}, "127.0.0.1", 0)
    first = _Source.instances[0]
    assert first.started and first.stopped


def test_a_single_camera_lost_for_good_stops_its_recorder_and_publisher(monkeypatch: pytest.MonkeyPatch) -> None:
    recorder, publisher = _Closable(), _Closable()
    monkeypatch.setattr(ms, "_recorder_for", lambda name, recording: recorder)
    monkeypatch.setattr(ms, "_publisher_for", lambda name, source, publishing: publisher)
    with pytest.raises(CameraUnavailableError, match="camera lost for good"):
        ms.serve_camera("lost", "127.0.0.1", 0, 640, 480, 15)
    assert recorder.flushed and publisher.stopped and _Source.instances[0].stopped


def test_the_publisher_starts_only_when_the_file_is_there_and_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    started: list[tuple[str, Any]] = []

    class Publisher(_Closable):
        def __init__(self, name: str, source: Any, config: Any) -> None:
            super().__init__()
            started.append((name, config))

        def start(self) -> None:
            started.append(("started", None))

    monkeypatch.setattr(ms, "FeedPublisher", Publisher)
    assert ms._publisher_for("cam", _Source(), None) is None
    assert ms._publisher_for("cam", _Source(), types.SimpleNamespace(enabled=False)) is None
    assert started == []
    config = types.SimpleNamespace(enabled=True)
    assert isinstance(ms._publisher_for("cam", _Source(), config), Publisher)
    assert started == [("cam", config), ("started", None)]


def test_a_surplus_client_is_answered_and_a_client_that_is_gone_does_not_break_the_server() -> None:
    server = BoundedThreadingHTTPServer(("127.0.0.1", 0), ms.BaseHTTPRequestHandler, 1)
    try:
        assert server._slots.acquire(blocking=False)  # the only slot is taken
        closed: list[object] = []
        server.shutdown_request = lambda request: closed.append(request)  # type: ignore[method-assign]

        class Gone:
            def sendall(self, _data: bytes) -> None:
                raise BrokenPipeError("client left")

        gone = Gone()
        server.process_request(gone, ("127.0.0.1", 1))
        assert server.refused == 1 and closed == [gone]
    finally:
        server.server_close()


@pytest.mark.parametrize("bad", [0, 1025, True, "4", 2.5, None])
def test_a_thread_limit_that_is_not_a_whole_number_of_threads_is_refused(bad: object) -> None:
    with pytest.raises(ValueError, match="max_threads"):
        BoundedThreadingHTTPServer(("127.0.0.1", 0), ms.BaseHTTPRequestHandler, bad)  # type: ignore[arg-type]


def test_a_device_that_opens_but_gives_no_frame_is_not_listed(monkeypatch: pytest.MonkeyPatch) -> None:
    released: list[int] = []

    class Cap:
        def __init__(self, index: int, _backend: int) -> None:
            self.index = index

        def isOpened(self) -> bool:  # noqa: N802 - cv2's own name
            return True

        def read(self) -> tuple[bool, Any]:
            return (True, None) if self.index == 0 else (False, object())

        def release(self) -> None:
            released.append(self.index)

    monkeypatch.setitem(sys.modules, "cv2", types.SimpleNamespace(VideoCapture=Cap, CAP_V4L2=200, CAP_ANY=0))
    assert discover_usb_devices(max_index=2) == []
    assert released == [0, 1]


def test_a_real_connection_over_the_limit_gets_the_503_line() -> None:
    """A real connection over the limit gets the 503 line and the server goes on."""
    server = BoundedThreadingHTTPServer(("127.0.0.1", 0), ms.BaseHTTPRequestHandler, 1)
    try:
        assert server._slots.acquire(blocking=False)
        thread = threading.Thread(target=server.handle_request, daemon=True)
        thread.start()
        with socket.create_connection(server.server_address, timeout=3) as client:
            client.sendall(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n")
            assert client.recv(4096).startswith(b"HTTP/1.1 503")
        thread.join(timeout=3)
        assert server.refused == 1
    finally:
        server.server_close()
