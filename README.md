# JR OS Lite · Build 020 RC1 (incomplete)

The four mandatory review fixes are published at f3c1617 and Linux regression suites pass on both architectures. At 1ab98e0, x86-64 repeated authenticated GNOME/Lite switching and lock tests pass; ARM64 greeter probing, native first-account setup and real App Center transactions remain unresolved. The actual full-size virtual installation passed with the preserved lightweight rootfs; the complete new GNOME payload is not yet qualified under the custom kernel. See the [current finalization record](docs/build020-finalization.md). **RC1 is incomplete; physical boot binaries remain withheld.**

At a208068, fresh Linux component tests pass on ARM64 and x86-64; repeated ARM64 rootfs builds match byte-for-byte (SHA-256 `bbf9a5477439301c41b1719919c3c99e454f95044564b1be8b2de70cdbfb274a`) and native Lite boot passes. Native first-account setup now appears on both architectures; its GTK 4 driver correction and App Center user-scope authorization fix still need qualification. Original screenshots and measured observations retain source/job/checksum provenance. No physical hardware changes, Android stays off, expenditure $0.

JR OS Lite is based on Debian 13 and targets the Lenovo Chromebook 100e Gen 5 MTK, Skywalker / Obiwan Rev 3 with MediaTek MT8189 ARM64. Build 020 adds genuine GNOME with compatible Yaru themes alongside the optimized Openbox JR Lite desktop. A graphical login/first-use selector and JR Settings remember the user's choice; switching requires logout. Full dual-session qualification is active, not complete. Chromebook boot, firmware acceptance and physical internal-storage isolation remain unverified; physical boot binaries are withheld.

| Area | Status |
| --- | --- |
| JR Lite | Real Openbox/JR shell; native ARM64 and x86-64 UI, window-management and installer-window regression tests pass at both tested resolutions |
| JR Desktop | Genuine Debian GNOME 48 with Yaru 24.04 themes and Dash to Dock; GDM integration, complete switching and lock tests are in progress. Exact Ubuntu 24.04/GNOME 46 parity is not claimed |
| Graphical image installer | Streams and verifies new regular image files with capacity, GPT, SHA-256, cancellation and recovery checks. Physical targets remain unavailable |
| Android | Real x86-64 development AOSP boot/app/security/stop tests passed in previous builds. ARM64 framework, crosvm/KVM and MT8189 Mali remain unqualified. Android stays off at startup |
| Debian 13 | Shared files, applications and runtime profile; systemd and GDM, with only the chosen desktop launched |
| External boot | Research FIT/GPT and custom-kernel virtual evidence are preserved. Current firmware policy, production security and physical isolation gates remain open |
| Build 001 preview | Separate HTML preview of the Try and Install screens |

See [Build 020 implementation and qualification](docs/build020-dual-desktop.md),
[verified Lite captures and measurements](hardware/build020-evidence/lite-verification.json)
and [project memory](PROJECT_MEMORY.md). A successful generic-kernel virtual
desktop is not evidence of Chromebook compatibility.

## Run the desktop

Use Python 3.10 or later with Tk and a graphical session. On the ThinkPad, run this from the repository.
This opens the JR controls application; it does not boot JR OS or start GNOME on Windows.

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
