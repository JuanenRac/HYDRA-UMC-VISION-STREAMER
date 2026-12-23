# =============================================================================
# HYDRA-UMC-VISION-STREAMER - tests/test_input_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Hostile or damaged input at the small edges: a tuning file that is large, missing or not JSON, camera entries that cannot be used, and log text with
secrets in nested, truncated or unbalanced shapes."""
from __future__ import annotations

from pathlib import Path

import pytest

from hydra_umc_vision_streamer.capture_tuning import TuningError, load_capture_tuning
from hydra_umc_vision_streamer.config import CameraConfig, ConfigError, _parse_camera
from hydra_umc_vision_streamer.log_redaction import redact_lines, redact_secrets

BEGIN, END = "-----BEGIN", "-----END"  # split so that no marker of a key is written whole in this file
BASE = {"name": "cam1", "width": 640, "height": 480, "fps": 15, "format": "MJPG"}


# ---------------------------------------------------------------- the tuning file
def test_a_tuning_file_over_the_size_limit_is_refused_before_it_is_parsed(tmp_path: Path) -> None:
    path = tmp_path / "tuning.json"
    path.write_text("{" + " " * 20_000 + "}", encoding="utf-8")
    with pytest.raises(TuningError, match="larger than 16384 bytes"):
        load_capture_tuning(path)


def test_a_tuning_file_that_is_not_there_is_named_not_crashed(tmp_path: Path) -> None:
    with pytest.raises(TuningError, match="cannot be read"):
        load_capture_tuning(tmp_path / "missing.json")


@pytest.mark.parametrize("raw", [b"{broken", b"\xff\xfe\xfd", b""])
def test_a_tuning_file_that_is_not_json_is_refused(tmp_path: Path, raw: bytes) -> None:
    path = tmp_path / "tuning.json"
    path.write_bytes(raw)
    with pytest.raises(TuningError, match="not valid JSON"):
        load_capture_tuning(path)


# ---------------------------------------------------------------- the camera list
def test_an_empty_camera_name_is_refused() -> None:
    with pytest.raises(ConfigError, match="name must not be empty"):
        _parse_camera({**BASE, "name": "", "device": "/dev/video0"}, 0)


def test_a_url_of_a_usb_camera_is_not_built() -> None:
    camera = _parse_camera({**BASE, "device": "/dev/video0"}, 0)
    assert isinstance(camera, CameraConfig)
    with pytest.raises(ValueError, match="non-ip camera"):
        camera.rtsp_url()


def test_an_ip_camera_url_brackets_an_ipv6_host_and_keeps_a_host_name_as_it_is() -> None:
    ip = {**BASE, "source_type": "ip", "rtsp_path": "stream1"}
    v6 = _parse_camera({**ip, "host": "fe80::1"}, 0)
    assert v6.rtsp_url() == "rtsp://[fe80::1]:554/stream1"
    named = _parse_camera({**ip, "host": "cam.local"}, 1)
    assert named.host_for_url() == "cam.local"
    assert named.display_target() == "rtsp://cam.local:554/stream1"


# ---------------------------------------------------------------- the log text
def test_a_secret_inside_a_nested_structure_is_removed_whole() -> None:
    text = 'start {"password": {"inner": "a}b\\"c", "x": [1, 2]}, "ok": 1} end'
    out = redact_secrets(text)
    assert out == 'start {"password": [REDACTED], "ok": 1} end'


def test_a_nested_value_that_is_cut_off_is_left_to_the_simple_patterns_and_does_not_crash() -> None:
    out = redact_secrets('log {"token": {"a": "unterminated')
    assert out.startswith("log ")


def test_a_second_secret_key_inside_an_already_redacted_span_is_not_processed_twice() -> None:
    out = redact_secrets('{"secret": {"password": {"v": 1}}, "after": 2}')
    assert out == '{"secret": [REDACTED], "after": 2}'


def test_a_private_key_with_a_begin_but_no_end_is_cut_from_the_begin() -> None:
    out = redact_secrets(f"before\n{BEGIN} PRIVATE KEY-----\nMIIEvQIBADANBgkq\nnever ends")
    assert out == "before\n[REDACTED]"


def test_a_private_key_split_over_two_log_lines_is_one_secret() -> None:
    lines = ["a", f"{BEGIN} RSA PRIVATE KEY-----", "MIIEowIBAAKCAQEA", f"{END} RSA PRIVATE KEY-----", "z"]
    out = redact_lines(lines)
    assert "MIIEow" not in "\n".join(out) and out[0] == "a" and out[-1] == "z"


def test_no_lines_give_no_lines() -> None:
    assert redact_lines([]) == []
