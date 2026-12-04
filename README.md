# JR OS Lite · Build 020 RC1 (incomplete)

The matching accessibility registration fix passed all four isolated ARM64/x86-64 session/locking trials at `696eb5e`. Its [prepared rootfs builder](docs/build020-rootfs-builder.md) is now the candidate integration path; fresh integrated-image qualification remains pending. RC1 is still incomplete.

Build 020 RC1 remains **incomplete**. See the [continuation checkpoint](docs/build020-resume-checkpoint.md) and [genuine screenshot index](docs/build020-screenshots.md). The complete ARM64 payload passed the actual 2,485,125,120-byte GUI installation/cancellation/retry, copied-image desktop boot, reboots, security replay and filesystem checks at 00c6f65; [original reports and scoped summary](hardware/build020-evidence/00c6f65-47326980259) are preserved. Both x86-64 desktop-session/lock jobs passed again at c155aed. Native first-account creation and JR setup passed on both architectures at 81bedd0; x86-64 authenticated reboot/persistence also passed at 469bb01, and ARM64 passed at 49b84c7; current repeated x86 reliability remains under investigation. The complete x86-64 App Center install/launch/remove/manual-refresh/idle-exit test passed at 52e7a50. ARM64 Lite-initial switching/locking passed at 8a9210d. ARM GNOME locking/store reliability, early candidate-kernel DRM/splash behavior (the actual devpts/terminal fix passed at 987131e), complete visible installer captures and the full Lite memory target remain open. Android stays off; physical binaries remain withheld. No physical changes, Build 021 or expenditure.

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
[genuine interface screenshots and their test scope](docs/build020-screenshots.md),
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
