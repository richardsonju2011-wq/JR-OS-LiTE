# JR OS Lite · Build 020 RC1 (incomplete)

Latest native diagnostics: GTK actions advance account provisioning, but the timezone entry does not implement AT-SPI GrabFocus. A pending driver correction selects focusable fields, falls back to ordinary Tab navigation and verifies real focus. Pending GDM probing skips unrelated GSD/portal trees; App Center retries timed-out read-only probes within its existing overall deadline and process-group cleanup. Genuine setup-review/authentication PNG and catalog progress capture are preserved under hardware/build020-evidence/e8ebdb3-47321828521. Existing-account setup passed; full account creation and package transactions remain unqualified. RC1 incomplete, Android off, physical gates retained, budget zero.

Follow-up at e8ebdb3: native GTK actions now advance initial setup through Welcome, keyboard and privacy on both architectures. It reaches the required Time Zone page; the driver now selects New York through its real search UI. App Center still fails a large accessibility-tree probe; transaction probes now request controls only and retain timeout cleanup. These fixes await CI. The complete-payload installer job 145002994247 is compiling the unchanged kernel; no installation result inferred. Capture-enabled installer/live/copied-disk PNG collection is prepared. RC1 incomplete, Android off, physical gates unchanged, expenditure zero.

Current resumed status: see docs/build020-resume-checkpoint.md. At 78f99c4 all four ARM64/x86-64 native session jobs passed. Complete-payload candidate-kernel boots passed at 2ab70fa; account creation/App Center remain unqualified. Native accessibility-action corrections and the complete-payload full-size installer test await CI. RC1 incomplete; Android off; no physical changes or spending. Genuine screenshots accompany verified visual changes.

Build 020 RC1 is **incomplete**. Both Linux component suites and repeated ARM64 rootfs/native Lite boot pass. ARM64 and x86-64 now pass four authenticated GNOME/Lite transitions from the Lite fixture, with remembered selection, shared files and Lite lock tests. Native first-account creation, reliable GNOME lock qualification, complete App Center transactions and the current-payload custom-kernel gate remain open. See the [current finalization record](docs/build020-finalization.md).

Real existing-account JR setup and native authorization pass on both architectures. Actual catalog cancellation/retry passes on x86-64, which reaches genuine Calculator discovery; ARM confirms cancellation but hits a catalog-verification timeout. New fixes for that timeout, missing Debian TLS certificates and GTK 4 actionable-widget detection require CI qualification. Original screenshots and scoped measurements retain source/job/checksum provenance. Android stays off; no physical changes, boot-binary release, Build 021 or expenditure ($0).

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
