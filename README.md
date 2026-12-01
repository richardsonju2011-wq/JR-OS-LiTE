# JR OS Lite · Build 004

JR OS Lite targets the Lenovo Chromebook 100e Gen 5 MTK, Skywalker / Obiwan Rev 3 with MediaTek MT8189 ARM64. Build 004 focuses on the first external boot and validates the desktop package with native Portage builds.

| Area | Status |
| --- | --- |
| Native JR desktop | Standalone Python/Tk application with image installer, Android controls, and a system snapshot |
| Graphical image installer | Creates a new regular disk image file after checking GPT and an expected SHA-256 |
| Android | Explicit start, status, and stop for a crosvm monitor on Linux. App shortcuts support an existing loopback guest connection. Real guest boot remains unverified |
| ChromiumOS | Pinned Skywalker wrapper has dependency, prebuilt, JR package, and checksum-producing image stages. SDK composition and Chromebook boot are pending |
| Build 001 preview | Separate HTML preview of the Try and Install screens |

## Run the desktop

Use Python 3.10 or later with Tk and a graphical session. On the ThinkPad, run this from the repository.

```powershell
py -3.12 -B scripts/desktop.py
```

On Linux, use `python3 -B scripts/desktop.py`. The **Open image installer** button opens the file installer. Supply a source raw image, a new `.img` or `.bin` target on a local filesystem supporting hard links, and a SHA-256 obtained from a trusted source. The installer displays progress, supports cancellation, and preserves an existing destination. Its layout and checksum checks leave boot compatibility to separate testing. It can also be invoked without a display.

```sh
python3 -B scripts/installer.py --headless --source source.bin \
  --destination new-copy.img --sha256 EXPECTED_SHA256
```

See [Android guest controls](docs/android.md), [ARM64 guest preparation](docs/guest-build.md), and [no-purchase build options](docs/build-infrastructure.md).

## Run validation

```sh
python3 -B scripts/validate.py
python3 -B scripts/test_inspect_image.py
python3 -B scripts/test_installer.py
python3 -B scripts/test_android_runtime.py
python3 -B scripts/test_chromiumos_integration.py
python3 -B scripts/test_desktop.py
python3 -B scripts/test_guest_profile.py
node --check preview/preview.js
node scripts/check-preview.cjs
```

Set `JR_TEST_GUI=1` when running the desktop tests with a display. Ubuntu CI supplies Xvfb. To serve the separate Build 001 preview, run `python3 -m http.server --bind 127.0.0.1 --directory preview 8010` and visit `http://127.0.0.1:8010`.

## Plan a Skywalker image with JR integration

```sh
python3 -B scripts/build.py --checkout /path/to/chromiumos --jobs 2 --integrate-jr
```

See the [first-boot runbook](docs/first-boot.md) and [Skywalker integration and hardware gates](docs/skywalker-build.md).
