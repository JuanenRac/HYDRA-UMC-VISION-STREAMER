# Changelog

## [Unreleased]

### Security

- **A camera login written in the 0.1.4 notes is replaced by a made-up one**, and a test now refuses any `rtsp://user:pass@` address outside the list of examples. The old text stays in the history of the repository: the password of those cameras must be changed.
- **Passwords with `/` or `@` in them, and passwords carried in the path (`user=`, `password=`, `pwd=`), are no longer shown** in logs, errors or the listed address of a camera.

### Fixed

- **The two waits of an IP camera now act:** they are given to the call that opens the stream; set afterwards OpenCV ignored them and each retry took about 30 seconds.
- **Losing a camera no longer leaves the process hanging when publishing is on:** the child is ended before its input is closed.
- **A stopped capture is never sent again and again as live video:** the stream ends when there is no newer frame.
- **`/latest.jpg`, `/latest.json` and the snapshot refuse an old picture:** past `maxFrameAgeMs` (new key of the capture tuning file, 5000 by default), measured on a clock that a change of the time does not move, they answer 503 and the snapshot is not complete.
- **An error inside the capture thread stops the server**, so its supervisor restarts it.
- **A recording that could not be written is answered `507` with `accepted: false`**, and does not start the wait between incidents.
- **Incident recording survives a change of the time:** waits and the ring use a steady clock, and the folders are pruned by a running number kept in `incident.json`, not by date.
- **`SIGTERM` stops the server in order**, so the incidents waiting for their last seconds are written and the publisher is closed.
- **The systemd unit can record, publish and use a token:** it reads the camera address with `--device-env`, takes `EXTRA_OPTIONS` from the file of the slot, has its own state folder and a higher memory ceiling.
- **The quick start command of the README exists:** `stream serve-all --config cameras.json --port 8100`, in the eight languages.

## [0.3.0] - Wider secret redaction and tests of the camera servers

### Added

- A screenshot in the README, in the eight languages, from a real run with made-up sample data.

- READMEs: the safety note says which real machines motion commands have moved (a 3D printer and a pick and place machine, not a CNC or a laser).

### Changed

- The README files in the eight languages state the current number of automated tests, 385.
- The coverage floor is raised to 95 % of lines and branches, after tests for the entry points that serve one or several cameras (a camera lost for good, a camera that cannot be opened, a busy server, a client that is gone), for a damaged tuning file or camera entry, and for secrets in nested, truncated or split log text.
- The name and e-mail of the author are now in the file headers.

### Fixed

- **The secret redaction covers more formats and leaves source code readable** (the shared module of the SDK): command flags of mosquitto, sshpass and curl, password names in other languages, `wpa_psk`, `?key=`, Google, Stripe, GitLab, HuggingFace and Telegram keys; `token = open(path)` and `"Bearer " + token` are no longer altered.

## [0.2.9] - Current shared tool, regenerated README and no scheduled workflows

- **The shared project tool is refreshed:** `doctor` counts a CHANGELOG note written right under the version heading, and the ecosystem release check reports a clear problem when `repositories` is not a list.
- **The README is regenerated from its source:** the iOS app is listed as SwiftUI in the related repositories, in the eight languages.

- **The shared tool lock no longer names the removed workflow:** `tools/shared_tools.lock.json` drops `dashboard-dispatch.yml`, which is not part of the repository any more.

- **No workflow runs on a timer any more:** the scheduled triggers (and the notice sent to the central dashboard, where there was one) are removed, so GitHub Actions only works on the software of this repository when it changes or when a person starts it.

## [0.2.8] - Hardening and fixes

- **A web page can no longer use this service through the browser of its own machine:** with no token configured, a page opened on the same computer could point its domain at 127.0.0.1 (DNS rebinding) and read from and post to the API. While the service listens on loopback with no token, a request whose `Host` or `Origin` header does not name this machine now gets `421`; `HYDRA_UMC_VISION_STREAMER_ALLOWED_HOSTS` lists other names to accept (comma separated). A service with a token is not affected.

- **A number too large for a float is refused instead of failing with an overflow:** every check of a finite number now goes through one helper, and a test keeps `math.isfinite` from being called anywhere else in the package.

- **Token and password files saved with a byte order mark are read:** a file written by an editor of Windows as "UTF-8 with BOM" kept the mark in front of the secret, so the credential was refused or could not be sent in a header. The mark is dropped now; a file in another encoding (UTF-16) is refused with a clear message.

## [0.2.7]

- **Every route of the stream service has a limit of simultaneous requests:** the server answers `503` with `Retry-After` to a request beyond `--max-threads` (1 to 1024, 64 by default) instead of starting one more thread, so `/latest.jpg` and `/snapshot.zip` cannot be used to exhaust the memory of the process; the viewers of `/stream` keep their own, lower limit (`--max-clients`). Tests hold two requests open and check the `503` of a third, the release of the slot and the limits of the option.

- **A camera address with a password on the command line is flagged:** `stream serve --device` prints a warning when the address carries a user or a password (it shows in the process list of the machine), and the new `--refuse-device-credentials` option stops with status 2 instead; the default only warns. `--device-env` and `--config` are unchanged.
- **The printed capture command keeps a camera path with `?` or `&` in one piece:** the address of an IP camera and the publishing address are quoted for a shell in the pipeline that `config gst` prints, so a path such as `/cam?channel=1&subtype=0` is no longer split into a second command when the line is pasted.
- **The manifest says the evidence is a simulator, as the honesty check of the README does:** `evidence` goes from `bench` to `simulator` (the stream service has been tried only against the simulator, not against real IP or USB cameras or a Hailo module), so the real-hardware line and the integration light of the status table follow it. **The README states the URTC bootloader check correctly and points to its own honesty check:** the shared safety notice no longer says that the URTC bootloaders behind the relay take a shared-key HMAC-SHA256 (the main board verifies an Ed25519 record and an expansion board installs only an image the main board confirmed), and the status lines no longer send the reader to a check "above" that is further down. README and its seven translations regenerated.
- **The SDK pin and the shared tools are up to date:** the SDK dependency names the newest release tag, and the shared tools are the canonical copies again.
- **A simulation bench for the capture loop:** `tests/test_simulation_bench.py` runs the real capture loop, buffer and frame metadata against a synthetic camera that follows a script drawn from a fixed seed (bursts of failed reads that are only jitter, a long silence, a device that comes back at once or only after several tries, one that never comes back) and checks the sessions, the numbering of the frames, the health, a viewer far slower than the camera, two thousand damaged JPEG headers and the reconnect schedule. The workflow "Simulation bench" runs it on every change, with the tests of the robustness of the streaming, and `docs/SIMULATION.md` describes it.
- **The coverage of the tests is measured on every change:** the workflow "Coverage floor" runs the whole suite under line and branch coverage and fails when it falls under 91 %.

All notable changes to this project are documented here.

- Build version synchronized with `hydra-umc.project.json` and the repository-native version source.

## [0.2.6] - **README: the platform statement:** a note says that where the README speaks of the CM5 it means the pilot bench that runs today, and that the target platform of HYDRA-UMC, an NVIDIA Jetson Orin NX 16 GB, is a design that has not been built or tested.
- The command line is tested in the same process: `tests/test_main_commands.py` (24 tests) calls `main()` directly, so the coverage run sees it (the earlier CLI tests run a child process). It checks `config validate`, `gst` and `mediamtx` (a missing file, an RTS

- **The command line is tested in the same process:** `tests/test_main_commands.py` (24 tests) calls `main()` directly, so the coverage run sees it (the earlier CLI tests run a child process). It checks `config validate`, `gst` and `mediamtx` (a missing file, an RTSP base that is not plain), the `stream simulate` bound and its failure branch, every refusal of `stream serve` and `serve-all` before the port is bound (flags that go together, camera not in the list, environment variable not set, short or unreadable token, address that is not loopback, broken recording, publishing or tuning file, bad snapshot skew), what is passed on to the server for a USB and an IP camera, a camera that does not open, Ctrl+C, and `discover-usb`. The server functions are stand-ins: nothing opens a camera or a socket. Coverage of `main.py` 55 to 99 %.
- **Fixed-seed fuzzing of the publishing file, the command line and the JPEG header reader:** `tests/test_publisher_fuzz.py` (4 tests, thousands of random blocks, names, frame rates and byte strings) checks that only the error of the module comes out, that every token of the command is plain and that a camera name is built into an address only when it is plain. It found that a header cut short was read as another layout instead of as unknown; it is unknown now, so the frame is fed.
- **The MJPEG publishing branch links, found by running it against a real GStreamer:** a payloader in front of `rtspclientsink` does not link (the sink takes the encoded media and payloads it itself), so the `mjpeg` codec ended at once on a real machine. The command now sends the parsed JPEG frames straight to the sink, like the H.264 branch. The manual workflow `Publish to MediaMTX` starts a real MediaMTX, publishes with both codecs through the service's own publisher and reads the stream back with a second GStreamer. The manual workflow is green for both codecs. The reason `mjpeg` never became ready on MediaMTX was the test frame, not the branch: GStreamer's JPEG payloader only accepts 4:2:0 and 4:2:2 frames and refuses a 4:4:4 one with "Invalid component" for every frame, so nothing was ever announced. The feeder now reads the chroma layout from the frame header (`jpeg_subsampling`), does not feed `mjpeg` frames of another layout and says in the publishing status why (use `h264` for them); the workflow generates 4:2:0 frames. 14 new tests.

- **The Hailo boundary is tested end to end against a stand-in `hailo_platform`:** `tests/test_hailo_runtime_fake_device.py` loads a detection model from a stand-in, builds it from the verified bytes without reopening the path, refuses empty bytes and a checksum mismatch before the device is touched, tolerates several outputs, and checks the resolution of a camera (including a transposed one) against the input shape of the loaded model. Simulator evidence only; a real compiled model and a real Hailo-8 are still untried.
- **The build test of the repository compiles only on CI or when allowed:** for the stacks that compile (`rust`, `go`, `android`, `flutter`, `firmware-c`), `tools/build_test.py` prints `BUILD_TEST=SKIPPED` with exit status 2 on a plain PC, never a pass; `ALLOW_LOCAL_BUILD=1` allows it and a CI runner always may. The `python` and `node` stacks are not locked.

## [0.2.5] - Private-key blocks are redacted in one linear pass: the shared redaction no longer takes quadratic time on a text with thousands of private-key BEGIN markers. (and 3 more changes)

- **Private-key blocks are redacted in one linear pass:** the shared redaction no longer takes quadratic time on a text with thousands of private-key BEGIN markers.

- **Documentation: the real IP camera verification is no longer claimed.** The README, its translations and the CLI reference now say that the IP camera path is covered by simulator tests only and that the verification against real IP cameras is pending on the bench.
- **`GET /latest.json` carries the frame as the SDK `FrameMeta` message:** a `frame_meta` object (`schema_version`, `frame_id`, `capture_ts_utc`, `width`, `height`, `pixel_format` `JPEG`, `session_id`) is added next to the existing fields, with the size read from the JPEG header; it is left out when the header cannot be read, and a test checks it against the SDK validator when the SDK is next to this repository.
- **The systemd template refuses a camera slot outside 1-8:** an `ExecStartPre` checks the instance name before the port is computed from it, so a mistyped instance fails at start instead of opening an unexpected port.

## [0.2.4] - The capture opens and reads the RTSP stream with timeouts so a camera that stops answering cannot block the reconnection, a USB camera asks for MJPG with a queue of one frame, and the bench test script lists what needs real cameras

- **Bench test script:** `docs/BENCH_TESTS.md` lists the checks of the USB format, the RTSP timeouts, the reconnection, the recorder, the publisher against a real MediaMTX and the Hailo model that need a real device, all marked not executed.
- **Bounded RTSP waits and a leaner USB capture (`--capture-tuning FILE`):** an RTSP camera is opened with an open timeout and a read timeout (5000 ms each by default), so a camera that stops answering ends the read and lets the reconnection policy act instead of blocking the capture thread; a USB camera is asked for MJPG frames and a queue of one frame, so the newest frame is served and not one that waited in a driver queue. `stream serve` and `stream serve-all` take an optional JSON file (`rtspOpenTimeoutMs`, `rtspReadTimeoutMs` from 100 to 120000, `usbFourcc` four characters or empty to keep the driver format, `usbQueueFrames` 1 to 16); a property the installed OpenCV does not know, or a camera that refuses it, is skipped. Tested with a stand-in capture that records the properties; not yet checked against a physical USB camera or a real RTSP camera that stops answering.
- **Ring recording with a trigger by event (off by default):** `stream serve` and `stream serve-all` take `--recording FILE`; the JSON file (`enabled` false unless it says true, `seconds` 10 by default and at most 600, `maxBytes` 64 MiB by default, `postSeconds` 5, `outDir`, `maxIncidents` 5, `minGapSeconds` 30) keeps the newest frames of each camera in memory, bounded by time and by size, and writes nothing until `POST /<camera>/record/trigger` with `{"reason", "source"}` arrives (the bearer token is needed when one is set). Then the ring, plus the frames of the post-roll, go to one folder of `outDir/<camera>/` built under a temporary name and renamed when complete: the JPEG files in capture order and an `incident.json` with the reason, the instant and the identity and SHA-256 of every frame. A second trigger inside the gap answers `429` and is not written, at most 4 incidents wait for their post-roll, and only the newest `maxIncidents` folders are kept. `GET /<camera>/record` shows the ring and `GET /<camera>/record/incidents` lists what is on disk. Tested with synthetic frames and a fake clock; nothing yet sends the trigger from a safety service.
- **Publishing to MediaMTX by running GStreamer (off by default):** `--publish FILE` (`enabled` false unless it says true, `gstLaunch`, `rtspBase`, `codec` `h264` or `mjpeg`, `bitrateKbps`, optional `mediamtxApi`, `restart`) starts `gst-launch-1.0` as a child process per camera, without a shell and with an argument list of plain tokens. The JPEG frames of the capture, which opens the camera once, are written to its standard input, `jpegparse` cuts them apart and `rtspclientsink` pushes them to `rtsp://<host>:<port>/<camera>`, where the `paths` of `config mediamtx` wait for a publisher; an IP camera's password never appears in an argument. A child that ends is started again after the delays of the reconnection policy and after the last attempt the state stays `given_up`; a machine without the program ends in `unavailable` at once. `GET /<camera>/publish` shows the state, the restarts, the frames sent, the last error (redacted) and, with `mediamtxApi`, whether MediaMTX says the path is ready. Tested against a stand-in program and a fake MediaMTX API; running it against a real GStreamer and a real MediaMTX still needs both installed.

## [0.2.3] - A synchronized snapshot of all the cameras, off by default

- **Synchronized snapshot of all the cameras (off by default):** `stream serve-all --snapshot-max-skew-ms MS` turns on `GET /snapshot.json`, which answers the identity of the newest frame of every camera (session, frame id, capture instant, age, size) and the skew between the earliest and the latest capture, and `GET /snapshot.zip`, which holds one JPEG per camera and that manifest. A snapshot is flagged `synchronized` only when every camera has a frame and the skew is within the limit (0 to 60000 ms); one that is not is still returned, flagged, and the archive is refused with 503 while a camera has no frame. Both routes need the token when there is one and answer 404 while the switch is off.

## [0.2.2] - The detection model built from the verified bytes and an introduction that no longer promises the Pi 5 ISP for USB cameras

- **The detection model can be built from the bytes the registry verified:** `load_hailo_detection_model(..., hef_bytes=..., expected_sha256=...)` builds the HEF from the bytes that `HYDRA-UMC-DETECTION-HEF` read and checked (`safe_load(..., keep_bytes=True)`) and never reopens the path, so a file replaced (or a symlink repointed) after the check cannot be what runs; the bytes are hashed again when a checksum is given, and empty or different bytes raise `ModelIntegrityError`. Without `hef_bytes` the path is opened as before. 4 tests.

- **The notes of the project manifest no longer carry a hand-written test count:** the counts went out of date at every change; the number of tests is stated by the README, which is checked against the code.
- **The introduction no longer promises the Pi 5 ISP for USB cameras:** the README (and its seven translations) and the diagram say that the frame pre-processing has no backend yet, because the ISP of the Raspberry Pi 5 serves cameras on the CSI connector, not USB cameras; `docs/CLI_REFERENCE.md` says the same.
- **README in the universal layout:** the README and its seven translations follow the layout that the four families share (22 sections in a fixed order), with an architecture picture and a repository-structure picture drawn from `docs/architecture.json` and `docs/structure.json`; the CI validator checks both pictures and the file tree.

- **The layout of the README is checked in the CI:** the validator runs `tools/universal_readme_check.py` and lists, as a warning, what differs from the universal layout of the README.

## [0.2.1] - Optional Bearer token for the stream and one shared secret redaction

- **The frame carries its identity, and one process can serve all the cameras.** Every part of the MJPEG stream has `X-Frame-Id`, `X-Session-Id` and `X-Capture-Ts` (the headers are ASCII, so the JPEG markers that `MjpegPlayer.kt` scans for cannot appear in them, and a browser ignores headers it does not know); `GET /latest.jpg` and `GET /latest.json` answer the newest frame and its identity and age (`data_age_ms`) without a stream. `stream serve --config FILE --camera NAME` takes the device, size and rate and the RTSP credentials from the list, and `stream serve-all --config FILE --port N [--camera NAME]...` serves the cameras of the list from one process and port (`/<name>/stream`, `/<name>/latest.jpg`, `/<name>/latest.json`, `/<name>/health`, `/health` for the whole set), with the client limit per camera, and stops if any camera is lost for good so the supervisor restarts it. The README no longer says the Pi 5 ISP converts USB camera frames (it serves CSI cameras through libcamera); the backend for USB is still to be chosen. Tested with fake sources, not with real cameras.
- **Optional Bearer token for the stream.** `stream serve --token-file FILE` (or `HYDRA_UMC_VISION_STREAMER_TOKEN`, at least 16 characters) makes every request but `GET /health` carry `Authorization: Bearer <token>` (constant-time comparison). On loopback no token is needed; any other address is refused at start without one.
- **One shared secret redaction**: the streamer carries the common module (`log_redaction.py`, kept identical by the SDK sync) and the shared test vectors; everything it logs, and the last error it keeps, passes through it, so tokens, `password=` values and bearer headers are masked as well as URL credentials.
- 1 new test of the vectors plus 1 of the log filter (109 in all).
- Building no longer changes the version; raising it is the explicit `bump` command (`python tools/hydra_project_tool.py bump`). The build scripts only report the version they built, and CI fails if a build script runs a bump.
- The build and run scripts use the Python of the `.venv` directly instead of an activate script, and create the venv with the `py` launcher when there is one; CI fails if a script activates a venv.
- The banner follows the animated style of the ecosystem banners, with the name, the kind and the technologies of the project.
- Added `tools/hydra_project_tool.py`: the same `validate`, `test`, `version`, `status` and `bump` commands in every repository. The checks run with `HYDRA_UMC_CI=1` and fail if the version changes; only `bump` changes it.

## [0.2.0]

- Build version synchronized with `hydra-umc.project.json` and the repository-native version source.
- The licence is written as GPL-3.0-or-later in every header and in the package metadata.

## [0.1.9]

- Build version synchronized with `hydra-umc.project.json` and the repository-native version source.
- Every SPDX identifier, file header, the package metadata, the service units and the README licence line now say GPL-3.0-or-later consistently (the LICENSE file keeps the full GPL-3.0 text).

## [0.1.8] - Shared viewers, camera give-up, masked credentials and safe pipelines

- **Every viewer gets every frame:** the capture buffer was shared and the first reader emptied it, so with two or three viewers on one camera the others were cut off on the first frame and reconnected in a loop. Readers now share the latest frame without consuming it, so `--max-clients` really allows several viewers.
- **A camera that is gone ends the process:** after the last reconnect attempt the capture thread stopped but the server kept serving an empty stream, so neither systemd nor the server noticed. The process now stops and exits with an error, and the new `GET /health` answers `200` while frames arrive and `503` (`connecting`, `stalled`, `given_up`) otherwise.
- **RTSP passwords stay out of logs:** the password inside an RTSP URL is masked in log lines, error messages and thread names, and `stream serve --device-env VAR` reads the URL from an environment variable so it does not appear in the process list.
- **Generated pipelines are safe and correct:** devices must be `/dev/videoN` (or a by-id/by-path link), hosts must be hostnames or IP addresses, RTSP paths and `--rtsp-base` cannot carry GStreamer syntax; IPv6 hosts are bracketed and RTSP paths normalised. An IP camera pipeline now uses `rtspsrc` (it used `v4l2src` with an empty device) without printing the password, and both branches use leaky, bounded queues so a slow consumer cannot grow memory or stall the other branch.
- **Smaller fixes:** `/stream?t=123` is served, a client that does not read its 503 no longer blocks new connections, `config validate` shows where an IP camera is, and an unused import is removed.
- **Docs:** examples use port 8100 and the environment variable for the URL, and the README (all languages) describes viewers, health and credential handling (105 tests).

## [0.1.7] - Stalled viewers release their stream slot, Portuguese README

- **A stalled viewer could hold a stream slot forever:** `/stream` caps concurrent viewers at `--max-clients` (default 5, a real 503 beyond that) to protect a CM5's Wi-Fi uplink, but the handler had no socket timeout. A client that opened `/stream` and then stopped reading (or never read at all) left its handler thread stuck in a write once the kernel buffers filled, and kept its slot until the process restarted - five such clients locked every real viewer out. A socket now times out after 30 seconds (`SOCKET_TIMEOUT_SECONDS`): a stalled client is dropped and its slot released, while a viewer that is merely slow keeps up with time to spare.
- **Tests:** a new test starts a one-slot server, connects a client that never reads from a source producing large frames, and checks that the slot is released; another pins the timeout (88 tests).
- **Docs:** the README test counts (86 and 83, which disagreed with each other) are corrected, the translations now mention the viewer cap and the timeout, and a README in Portuguese (`README_por.md`) joins the other translations.

## [0.1.6] - Real max-concurrent-clients cap on /stream

- **`mjpeg_server.py`'s `/stream` now caps concurrent viewers** (`--max-clients`,
  default 5) - found on code review: nothing bounded how many
  clients could open the MJPEG stream at once. Each open connection is
  its own real outbound stream on a CM5 deployment with a limited
  Wi-Fi uplink; enough simultaneous viewers could genuinely saturate it.
  A request over the limit gets a real `503` with `Retry-After`,
  before ever touching the capture source. 3 new tests, one driving the
  real `Handler.do_GET` end to end through a simulated client
  disconnect to prove a held slot is actually released, not leaked.

## [0.1.5]

- **`mjpeg_server.py` buffers a real `Frame`, not just bare bytes.**
  `FrameBuffer[bytes]` carried a plain JPEG payload with no way to tell
  which capture session, which frame within it, or when it was actually
  captured. New `Frame` dataclass (`payload`/`frame_id`/`session_id`/
  `capture_ts`) is what `FrameBuffer[Frame]` now stores: `frame_id` is a
  real monotonic counter per session, `session_id` is a fresh uuid
  assigned on start and on every real reconnect (so frames from before
  and after a dropped link are never conflated as one continuous
  stream), and `capture_ts` is the real wall-clock instant right after
  `cv2.VideoCapture.read()` succeeds - before JPEG encoding, not when it
  reached the buffer or a client. The real HTTP wire format
  (`multipart/x-mixed-replace`) every client (MjpegPlayer.kt, CameraPIP)
  already expects is completely unchanged - only `frame.payload` ever
  reaches the socket. 2 new tests, 3 existing ones updated to push/read
  real `Frame` objects instead of bare bytes; one existing reconnect
  integration test extended to also prove a real session_id change end
  to end. 83 total tests. Confirmed via a real git-stash-based
  regression check that the new/updated tests fail against the pre-fix
  source. README x7 synced (test count and feature description).

## [0.1.4]

- **`mjpeg_server.py`'s live capture loop now actually reconnects** (new
  `_open_capture()`/`_reconnect_once()`, wiring `reconnect.py`'s own
  `ConnectionTracker` into `_capture_loop()`) - found on code review: the real, tested exponential-backoff `ConnectionTracker` was wired
  only into the
  `stream simulate` CLI path - the live capture loop that talks to real
  hardware never used it, just re-reading a possibly-dead
  `cv2.VideoCapture` with an ad-hoc sleep (capped at 1s) instead of ever
  releasing and reopening it. Past `RECONNECT_AFTER_CONSECUTIVE_FAILURES`
  (10) consecutive failed reads - real, ordinary jitter below that -
  the loop now actually releases and reopens the device on
  `ConnectionTracker`'s own deterministic backoff schedule, and cleanly
  stops itself (a real, honest `GIVEN_UP` outcome in `last_error`) after
  its configured attempt limit rather than retrying forever. New
  end-to-end tests (a fake `cv2.VideoCapture` simulating a real
  disconnect-then-recover, and a real persisted-disconnect) prove both
  the recovery and the give-up path against the real capture loop and
  thread, not just the underlying `ConnectionTracker` in isolation.
- **`.github/workflows/ci.yml`** - the real `tests/` pytest suite is now
  actually installed and run in CI, matching the fix already landed in
  sibling repos this session. This repo's own baseline workflow only ever
  compile-checked (`py_compile`) `.py` files - it never ran `pytest`, so a
  regression in `tests/` could be merged without CI ever failing. CI-only
  fix, no runtime code changed, no version bump.
- **New `discover-usb` CLI subcommand** (`main.py`/`mjpeg_server.py`'s new
  `discover_usb_devices()`) - real USB/V4L2 device enumeration for
  `HYDRA-UMC-SERVER`'s new "Discover USB Devices" camera-config button
  (that project's own `GET /api/camera/discover-usb-devices` shells out
  to this exact subcommand). Probes indices `0..max-1` with the same
  real `cv2.VideoCapture`/backend-selection logic `stream serve` already
  uses (`CAP_V4L2` on Linux/CM5, `CAP_ANY` elsewhere) - an index this
  reports as available is genuinely the same one `stream serve --device
  <index>` would open. Reads a real frame per candidate, not just
  `isOpened()` (some backends report a device as open even with nothing
  attached - the first real read is the honest check), and always
  releases every probed device immediately. Prints a plain JSON array
  to stdout: `[{"index": 0, "available": true, "width":.., "height":..}]`.
  Verified live against this dev machine's own real integrated camera
  (found at index 0, 1280x720). Real test coverage
  (`tests/test_mjpeg_server.py`: only real working indices returned, an
  empty scan when none are available, every probed device released, and
  the real "opencv-python not installed" degradation path) - also fixed
  a real, pre-existing gap in that same test file while there:
  `test_start_raises_clear_error_without_opencv` assumed cv2 is never
  installed wherever this suite runs, which is false on this same dev
  machine - now forces the import to fail via `sys.modules` instead of
  relying on the environment.
- **Documentation: the 2nd pair of real IP cameras is now also verified end
  to end.** `[0.1.0]`'s own entry below documented 2 of 4 real cameras
  working; the other 2 needed their own real RTSP path (`profile0`, found
  on the camera's own config screen) rather than the first pair's `/11` -
  not a credential or firmware issue as that entry's own wording implied.
  Verified for real: `stream serve --device
  "rtsp://user:pass@192.168.0.204:8554/profile0"` (and the same for
  `.203`) opens the real camera and serves real MJPEG frames over HTTP.
  README (all 7 languages) and `docs/CLI_REFERENCE.md` updated to state
  4 of 4, not 2 of 4.
- **Documentation: the README's own "75 tests" claim (all 7 languages)
  never picked up the new reconnect/discover-usb test coverage above** -
  the real count is 81 (`python -m pytest tests/ -q`), synced everywhere
  it was quoted.

## [0.1.3]

- **New real `Dockerfile`**, closing the real gap HYDRA-UMC-VISION-NODE's
  own `docker-compose.yml` named ("still skeleton-stage... no Dockerfile
  of their own"). Deliberately NOT the official `python:*-slim` image:
  this project's own `pyproject.toml` already documents why OpenCV is
  installed via the Debian `python3-opencv` apt package rather than
  pip's `opencv-python` (no source build on ARM, the real CM5 target) -
  a `debian:bookworm-slim` base + a venv with `--system-site-packages`
  inherits that apt-installed `cv2` while still isolating this
  project's own install, without needing Debian's
  `--break-system-packages`. `--device`/`--port` are real, required,
  per-invocation CLI flags (one real camera, one real container) - this
  image ships no default beyond `--help`; HYDRA-UMC-VISION-NODE's own
  `docker-compose.yml` now sets a real `command:` per camera instead.
  Not build-tested (no Docker runtime on this dev machine).

## [0.1.2]

- **Fixed a real bug in `validate_frame_matches_input()`** (found on code review): the pre-flight check comparing a camera's
  configured resolution against a loaded Hailo model's expected input
  tensor only compared TOTAL byte counts, never width against width and
  height against height individually - a camera misconfigured with its
  width/height transposed relative to what the model expects (e.g.
  `1080x1920` against a model expecting `1920x1080`) has the exact same
  byte count either way, so the check let a genuinely transposed frame
  through silently. Now compares width and height explicitly in addition
  to the byte-count check. Real regression test added
  (`test_validate_frame_matches_input_rejects_a_transposed_resolution`).
  Not yet reachable from a live pipeline (Hailo-8 hardware integration is
  still pending), so no real deployment was ever affected by this - caught
  before it could be.

## [0.1.1]

- Build version synchronized with `hydra-umc.project.json` and the repository-native version source.

## [0.1.0] - real RTSP IP camera support

- **`config.py`** - `CameraConfig` now has a real `source_type` field
  (`"usb"`, the default matching every existing config file unchanged, or
  `"ip"`), with `host`/`rtsp_port`/`rtsp_path`/`username`/`password` for
  the `"ip"` case and a real `rtsp_url()` builder (userinfo
  percent-encoded via `urllib.parse.quote`, so a real password containing
  `@`/`:`/`/` can never be misparsed as a second URL delimiter). The
  duplicate-connection check now compares `host:port+path` for IP cameras
  instead of the always-empty `device` field, so a real second IP camera
  is never falsely flagged as a duplicate of the first, while the same
  physical camera's own main/sub streams (same host, different
  `rtsp_path`) correctly are not treated as duplicates either.
- **`mjpeg_server.py`** - `MjpegCaptureSource`/`stream serve` now open a
  real RTSP IP camera the same way they already open a real USB/V4L2
  device: a `device` string starting with `rtsp://` picks
  `cv2.CAP_FFMPEG` (OpenCV's own bundled RTSP support, no new
  dependency) instead of the V4L2/CAP_ANY logic that only applies to a
  local device. Also fixed a real, live-reproduced gap in the same
  handler: a client disconnecting mid-stream on Windows raises
  `ConnectionAbortedError`, which the existing
  `except (BrokenPipeError, ConnectionResetError)` didn't cover -
  printed an unhandled traceback to stderr for a perfectly normal
  disconnect (never a crash risk the way `HYDRA-UMC-SERVER`'s own
  equivalent gap was - `ThreadingHTTPServer` isolates it to one request
  thread - just noisy).
- **Verified end to end against real hardware:** 2 of 4 real
  IP cameras on the local network opened and streamed real H.264 frames
  through the complete real path - `config.py`'s `rtsp_url()` ->
  `mjpeg_server.py`'s new RTSP capture path -> `stream serve`'s own HTTP
  MJPEG server -> `HYDRA-UMC-SERVER`'s real `GET /api/camera/:id/stream`
  proxy (8.5MB of real frames over 4s). Both real cameras share
  `Hipcam RealServer/V1.0` RTSP firmware, main stream on `/11`, sub
  stream on `/12`. The other 2 (different RTSP/HTTP firmware,
  `H264DVR 1.0`) rejected every credential/path combination tried
  (401 Unauthorized) - real, not-yet-resolved; needs either the real
  admin-panel credentials for that specific camera or RTSP explicitly
  enabled there first, not something to guess further at.
- Real test coverage added to `tests/test_config.py` (10 new cases:
  valid IP camera parsing, `rtsp_url()` with and without credentials,
  percent-encoding a password with special characters, missing
  host/rtsp_path, invalid port, invalid source_type, USB+IP cameras
  coexisting in one config file, and the corrected duplicate-connection
  check both firing on a real duplicate and NOT firing on the same
  camera's own main/sub streams).

## [0.0.9] - bounded, typed camera configuration + cross-platform capture backend

- **`config.py`** - camera-list loading now rejects non-object entries,
  boolean dimensions and configurations with more than the documented eight
  cameras. Invalid data fails before it can generate a partial pipeline or
  MediaMTX relay configuration.
- Added regression tests for each rejected input shape.
- **`mjpeg_server.py`** - `stream serve`'s real V4L2 capture no longer
  hardcodes `cv2.CAP_V4L2` unconditionally. That backend only exists on
  Linux, so `MjpegCaptureSource.start()` failed to open any camera at all
  on a non-Linux dev machine - not a hardware problem, a backend that
  can't exist there. The real Linux/CM5 deployment target is unchanged
  (still pins `CAP_V4L2` there); off Linux it now lets OpenCV pick that
  platform's own real backend (`CAP_ANY`, e.g. DirectShow/MSMF on
  Windows), which is what let a real laptop webcam be captured and
  proxied through HYDRA-UMC-SERVER's own `/api/camera/:id/stream` for
  the first time outside the CM5 itself.

## [0.0.8] - Real CM5 deployment for `stream serve`

- **`systemd/hydra-umc-vision-streamer@.service`** (new) - templated unit,
  one instance per admin-assigned camera slot (`hydra-umc-vision-streamer@N`,
  N matching the same `cameraId` HYDRA-UMC-STUDIO's admin panel already
  assigns). Recomputes the exact `8100 + cameraId - 1` port
  HYDRA-UMC-SERVER's own `GET /api/camera/:id/stream` proxy already expects,
  runs as an unprivileged system account granted only the `video` group
  (real Debian default ownership of `/dev/video*`), no `PrivateDevices`
  (that would hide the camera from the unit entirely).
- **`systemd/cameras.env.example`** (new) - the one thing this unit needs
  per slot: `DEVICE=/dev/videoN`, deliberately a manual admin assignment
  (see the file's own header for why an automatic guess isn't attempted -
  a machine with more than one USB camera has no reliable way to know
  which node is which slot without a person deciding).
- **`HYDRA-UMC-OS/provisioning/install_vision_streamer.sh`** (new, that
  repo) - installs the real `python3-opencv`/`v4l-utils` apt packages,
  copies `src/` the same way `install_datalake.sh` already does, installs
  the unit above. Installs the capability only; enabling a specific camera
  slot is a printed manual follow-up, on purpose.
- Real gap still open: not yet verified against a physically-connected USB
  camera - `tests/test_mjpeg_server.py` mocks `cv2.VideoCapture` at the
  module boundary; real hardware verification is still pending.

## [0.0.7] - Real v0 capture+serve: `stream serve` (mjpeg_server.py)

- **`mjpeg_server.py`** (new) - opens a real V4L2 device via OpenCV,
  JPEG-encodes real captured frames, and serves them as a real HTTP MJPEG
  multipart stream, reusing this project's own already-real, already-
  tested `FrameBuffer` (`buffer.py`) for the exact bounded-backpressure
  reasoning that module already documents. Closes the exact gap this
  project's own `main.py` docstring already named as future work
  ("Actually running the generated pipeline... against physical USB
  cameras... is still future work") for the one thing needed today -
  real live video from a real USB webcam - deliberately not the full
  GStreamer/Hailo-8 tee/inference pipeline `pipeline.py` still describes
  for tomorrow (see that module's own docstring for why OpenCV, not
  GStreamer, for this v0). New `stream serve` CLI subcommand
  (`--device`/`--addr`/`--port`/`--width`/`--height`/`--fps`).
- **`tools/build_test.py`** now actually runs this repo's own real
  `tests/` pytest suite (65 tests) - real gap found live: it only ever
  syntax-checked Python sources before, so a real regression could pass
  `build_test.py` cleanly.

## [0.0.6] - Real HailoRT integration boundary, prepared ahead of the Hailo-8 module

- **Added `src/hydra_umc_vision_streamer/hailo_runtime.py`** (new) - a
  real HailoRT (`hailo_platform`) integration boundary, so this pipeline
  is ready to actually feed the Hailo-8 the moment a real module is
  attached, rather than starting that work from zero then.
  `open_vdevice()` and `load_hailo_detection_model()` are written against
  the real, confirmed HailoRT Python API (`VDevice`, `HEF`,
  `ConfigureParams.create_from_hef(..., interface=HailoStreamInterface.PCIe)`),
  lazily imported (same pattern as this ecosystem's other real hardware
  transports) so this development machine, which has no `hailort`
  installed, degrades to a clear `HailoNotAvailableError` instead of a
  bare `ImportError`. Also added real, hardware-independent pre-flight
  validation - `expected_input_frame_bytes()` /
  `validate_frame_matches_input()` - that catches a camera resolution
  configured in `config.py` not matching a loaded model's real input
  tensor shape before a single frame is ever pushed at the device.
  Deliberately does not parse a real detection model's NMS output byte
  layout yet - that's the next real step once a real `.hef` exists to
  verify it against, not guessed at here. `hailort` added as a new
  `[project.optional-dependencies]` extra (`pip install .[hailo]`); never
  required. 9 new tests (61 total).

## [0.0.5] - Two real bugs closed on code review

- **`src/hydra_umc_vision_streamer/main.py`** - `stream simulate` no longer
  crashes with an unhandled `ZeroDivisionError` on `--consumer-rate 0`
  (argparse only enforced `type=int`, not a minimum). `_cmd_stream_simulate`
  now rejects a non-positive `--consumer-rate` up front with a clean
  `error: --consumer-rate must be a positive integer` message and exit
  code 1, the same pattern the other `_cmd_*` handlers already use for
  bad user input.
- **`src/hydra_umc_vision_streamer/config.py`** - `_parse_camera()` only
  checked that `camera.name` was non-empty; unlike `device` (which must
  start with `/dev/`), no characters were restricted, even though
  `camera.name` is interpolated unescaped into both a hand-built YAML
  file (`mediamtx_config.build_mediamtx_paths_yaml`) and a
  `gst-launch-1.0` pipeline string (`pipeline.build_capture_pipeline`) -
  the two generators the README says must agree with this module in
  shape. A name containing a colon, space, or newline could corrupt
  either generator's output. `_parse_camera()` now restricts `name` to
  `^[A-Za-z0-9_-]+$`, rejecting an unsafe name at config-parse time -
  the earliest point in the pipeline, before either generator ever sees
  it - instead of downstream in generated YAML or gst-launch syntax.
- 4 new regression tests - `test_stream_simulate_rejects_zero_consumer_rate`
  in `test_cli.py`; `test_name_with_unsafe_characters_rejected`,
  `test_name_with_newline_rejected`, and
  `test_name_with_hyphen_and_underscore_still_parses` (a legitimate name
  still parses fine) in `test_config.py` - 49 total, all passing.

## [0.0.4] - Real bounded buffering and deterministic reconnection

- **`src/hydra_umc_vision_streamer/buffer.py`** (new) - `FrameBuffer`, a real fixed-capacity queue that drops the OLDEST item (not the newest) once full: the honest backpressure policy a live relay needs so a slow consumer (a saturated network link, an inference stage falling behind) can never make this process's own memory grow without bound. `push()` reports whether it had to drop something; `dropped_count` gives real, cumulative visibility into how much a slow consumer actually cost.
- **`src/hydra_umc_vision_streamer/reconnect.py`** (new) - `ReconnectPolicy`/`ConnectionTracker`, a real, deterministic exponential-backoff reconnect policy (no jitter, same pattern as `HYDRA-UMC-NODE-HEALING/src/watchdog/retry.go`) for a camera/relay link that drops. `ConnectionTracker` never sleeps or touches a real socket itself - it only tracks state (`connected`/`reconnecting`/`given_up`) and returns the real scheduled delay, which is what makes the whole backoff schedule (including honestly giving up after `max_attempts`, never retrying forever) exactly reproducible in a test.
- **`main.py`** - new `stream simulate` subcommand: a real, deterministic end-to-end demonstration pushing thousands of synthetic frames through a bounded `FrameBuffer` with a deliberately slow consumer, then driving a simulated disconnect through the real reconnect policy - prints the real max buffer size observed (must never exceed the declared bound), the real dropped-frame count, and the real backoff schedule.
- 21 new tests (`test_buffer.py` including a 50,000-push stress test proving the buffer's real size never exceeds its bound, `test_reconnect.py` covering the full backoff schedule and the honest give-up path, plus 3 new CLI round-trips) - 45 total. Verified live: a slow consumer (`--consumer-rate 1000`) against an 8-frame buffer over 1000 pushes never exceeds size 8 and reports 972 real drops; a fast consumer (`--consumer-rate 1`) reports 0 drops; the default reconnect policy's schedule matches `[0.5, 1.0, 2.0, 4.0]` before honestly giving up.

## [0.0.3] - Real v0: camera config, GStreamer pipeline, and MediaMTX generation

- **`src/hydra_umc_vision_streamer/config.py`** - `CameraConfig` (name,
  device, width, height, fps, format) and `load_cameras()`, which
  schema-validates a JSON camera list: device must start with `/dev/`,
  dimensions/fps must be positive integers, format must be one of
  `MJPG`/`YUYV`/`H264`, and camera names/devices must be unique.
- **`src/hydra_umc_vision_streamer/pipeline.py`** - `build_capture_pipeline()`
  generates the exact `gst-launch-1.0` description this project intends
  to run for a camera: `v4l2src` with format-appropriate caps and
  decoder, a `tee` splitting into an `appsink` branch (for the future
  Hailo-8 inference process) and an `rtspclientsink` branch (pushing to
  the future MediaMTX relay).
- **`src/hydra_umc_vision_streamer/mediamtx_config.py`** - `build_mediamtx_paths_yaml()`
  generates the `paths:` section of a `mediamtx.yml`, one
  `source: publisher` entry per camera, hand-rolled rather than pulling
  in PyYAML for a shape this simple; `rtsp_url_for()` derives the single
  RTSP path both the pipeline and the MediaMTX config need to agree on.
- **`main.py`** - new `config validate --config PATH`, `config gst
  --config PATH --camera NAME [--rtsp-base URL]`, and `config mediamtx
  --config PATH [--out PATH]` subcommands.
- 24 tests (`test_config.py`, `test_pipeline.py`, `test_mediamtx_config.py`,
  `test_cli.py`).
- `pyproject.toml` - added a `dev` extra (`pytest`).
- `build.sh`/`build.bat` - fixed the version-bump step ordering, added
  the real test-suite step, and the no-autoclose-on-double-click
  behavior common to the rest of the ecosystem's scripts.
- `run.sh`/`run.bat` - now forward CLI arguments through to the entry
  point instead of ignoring them.
- Still out of scope: actually opening a V4L2 device, running the
  generated pipeline through real GStreamer, and driving the Hailo-8
  runtime - all of that needs physical USB cameras and hardware this
  environment doesn't have.

## [0.0.2]

Polish pass: copyright headers normalized across `main.py`, `__init__.py`,
`bump_version.py` and `build.sh`/`build.bat`/`run.sh`/`run.bat`; "why"
comments added; this `CHANGELOG.md` added; README (5 languages) expanded
with an Advanced Technical Information section, a detailed Build & Run
walkthrough with troubleshooting, a dateless "Current Status & Next
Steps" section replacing the previous dated roadmap, and a full Related
Projects section. No behavior change - the bump is this verification
build.

## [0.0.1]

Real build verification. `build.sh`/`build.bat` run end-to-end for real:
version bump, `.venv` creation, editable install, `python -m compileall`
clean across `src/`. `run.sh`/`run.bat` executed the entry point for real,
printing name + version + role. No business-logic change - the bump is the
recorded event.

## [0.0.0]

Initial skeleton: `pyproject.toml` (package metadata, no runtime
dependencies yet), `src/hydra_umc_vision_streamer/` (`__init__.py` +
`main.py` entry point reading its version from installed package
metadata), `bump_version.py` (version bump),
`build.sh`/`build.bat` (venv + editable install + compile-check) and
`run.sh`/`run.bat`.
