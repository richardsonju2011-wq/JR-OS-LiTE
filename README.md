# JR OS Lite · Build 007

JR OS Lite targets the Lenovo Chromebook 100e Gen 5 MTK, Skywalker / Obiwan Rev 3 with MediaTek MT8189 ARM64. Build 007 preserves the Debian rootfs and adds hardware inventory, kernel security review and evidence checks for physical boot readiness. Chromebook boot and firmware acceptance remain unverified.

| Area | Status |
| --- | --- |
| Native JR desktop | Standalone Python/Tk application with image installer, Android controls, and a system snapshot |
| Graphical image installer | Creates a new regular disk image file after checking GPT and an expected SHA-256 |
| Android | Explicit start, status, and stop for a crosvm monitor on Linux. App shortcuts support an existing loopback guest connection. Real guest boot remains unverified |
| Debian 13 | ARM64 rootfs with systemd, LightDM, Openbox, and Debian-built dependencies |
| External boot | A file-only pipeline builds a signed research FIT and checks its signature and disk layout. Kernel security, exact SKU, firmware policy and physical isolation need review |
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
python3 -B scripts/test_debian_external.py
python3 -B scripts/test_desktop.py
python3 -B scripts/test_guest_profile.py
node --check preview/preview.js
node scripts/check-preview.cjs
```

Set `JR_TEST_GUI=1` when running the desktop tests with a display. Ubuntu CI supplies Xvfb. To serve the separate Build 001 preview, run `python3 -m http.server --bind 127.0.0.1 --directory preview 8010` and visit `http://127.0.0.1:8010`.

## Build Debian ARM64

See the [Debian build and virtual-boot instructions](docs/debian-build.md) and [MT8189 hardware review](docs/debian-hardware.md). The [Build 004 runbook](docs/first-boot.md) remains available for the previous ChromiumOS foundation.

See [Build 006 commands and the hardware validation runbook](docs/build006-validation.md) for candidate preparation and the exact remaining gates.

Use the [Build 007 hardware diagnostics and release review](docs/build007-hardware.md) for the current physical-boot workflow.
