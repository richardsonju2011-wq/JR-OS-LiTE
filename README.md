# JR OS Lite · Build 020 RC1 (incomplete)

The native delayed-password baseline now passes on ARM64 at 19bb8b2/job 145453542686 with the finite two-minute request bound; the matching x86 baseline 145453542790 passes too. The earlier x86 baa04cb baseline/software runs both passed actual negative/modal/correct authentication and fsck, with observed agent RSS 87,392 versus 34,484 KiB and full-desktop post-authentication RSS above 100 MiB. However, their independent rootfs archive hashes differ despite matching package inventory/source hashes. These are observations, not a fully controlled attribution or a production optimization. No production renderer change is adopted. The next comparison must use the same immutable archive for both profiles; cross-build byte differences need file-level diagnostics. Existing strict repeated-build checks remain unchanged.

Added pending optional-login qualification uses the real six-page setup GUI and native AccountsService authorization to change password login to optional automatic login, persists the selected GNOME/Lite mode, performs a genuine guest reboot, checks unchanged preference hashes and exclusive selected desktop, then requires Escape/wrong-password rejection and correct native screen-lock unlocking. Both architectures/modes are included; clean shutdown/read-only fsck and saved completion are required. Only disposable VM fixtures change; no Chromebook settings are accessed. Python/Bash syntax passed; no runtime pass is inferred. Browser-install variants remain unqualified. RC1 incomplete; Android off; no kernel source/config, overlays, Android runtime or physical changes; boot binaries withheld; $0 spent.

Native normal-close regression at baa04cb/run 47449783010 passed both architectures (x86 job 145448327913, ARM64 145448328397) at 1366x768 and 1920x1080, including actual Openbox/Tk popup close and continued desktop interaction. Original component screenshots/reports/provenance are preserved under hardware/build020-evidence/baa04cb-47449783010; these are native Xvfb component tests, not full OS boots. All 1,031 then-preserved original evidence files matched provenance and Git index. The corrected full-size candidate-kernel rerun is 47450059629/job 145449262645 and remains pending.

The actual x86 delayed native authorization baseline at baa04cb/job 145448328584 passed after 56.71 seconds from prompt observation, with real wrong-password PAM rejection, native modal error acknowledgment, correct authorization, unchanged agent PID, memory/maps collection and fsck. Original evidence is preserved under hardware/build020-evidence/baa04cb-47449783029. ARM baseline 145448328117 acknowledged the real error but reached the 90-second client deadline just before correct-password retry; no ARM authorization or memory pass is inferred. Pending fix gives only the interactive AccountsService request a finite 120-second client timeout and 150-second subprocess bound; other commands retain their existing limits. The regression retains every native password assertion. No production renderer optimization is adopted without both profiles passing on both architectures.

Automatic approval review rejected cancelling five active qualification runs because their duplicate status was not sufficiently established and stopping them could waste substantial work. They were left running; no workaround or further cancellation is used. RC1 incomplete; Android off; no kernel source/config, overlays, Android runtime or physical Chromebook changes; physical binaries withheld; $0 spent.

Actual candidate-kernel source 977ee7a/job 145425334952/run 47443004461 passed both integrated desktop/security boot steps, but the full-size installer step failed before copying. After real negative/positive idle-lock recovery, it displayed the genuine 1920x1080 Try/Install window; the test then used xdotool windowclose, which calls XDestroyWindow rather than the normal EWMH close protocol. Original logs show X_UnmapWindow BadWindow and JR desktop exit, followed by readiness failure. Original failed installer reports and separately passing boot/security evidence are preserved under hardware/build020-evidence/977ee7a-47443004461. No new installation pass is claimed. Pending correction sends wmctrl -ic, waits for the real window to disappear and requires the unchanged desktop PID. Both-architecture native GUI regression also closes the actual popup through Openbox and verifies the desktop survives.

The 83bbab0 x86 delayed-password trial still failed after the longer finite request timeout; no successful authorization or memory improvement is claimed. LXPolkit upstream source explicitly displays a modal Authentication failed!/Wrong password? message before resetting the password entry. Pending test correction acknowledges only the actual matching native error dialog's OK button after real PAM rejection, then retries normal password entry; it does not bypass or alter authentication. Original failed logs/PNGs are preserved under hardware/build020-evidence/83bbab0-47448333581. Source references: https://github.com/lxde/lxsession/blob/master/lxpolkit/lxpolkit-listener.c and https://github.com/jordansissel/xdotool/blob/master/xdo.c . Changed fixture syntax passed; real Linux results pending. RC1 incomplete; Android off; no kernel source/config, overlays, Android runtime, firmware, security-setting or physical storage changes; binaries withheld; $0 spent.

Native authorization experiment 1bf0c50 baseline jobs 145438757066 (ARM64) / 145438757165 (x86) failed both real setup attempts with Error: Timeout was reached; wrong-password PAM rejection was observed, but no successful authorization or memory result is accepted. Detailed ARM failure evidence is preserved under hardware/build020-evidence/1bf0c50-47446958333. The product interactive AccountsService gdbus request had no explicit client timeout despite the outer subprocess allowing 120 seconds. Pending fix supplies a finite 90-second interactive request timeout, preserving native Polkit/PAM/readback/partial-failure controls. Its new actual-VM regression waits 30 seconds at the real password prompt, submits an incorrect password, requires real PAM rejection, then authenticates correctly on the same operation before measuring. The disposable setup driver gets a finite 180-second bound only for this retry test. No authentication policy, password, lock, kernel or production renderer is changed. Local setup tests: three passed, three Linux/GUI skips; changed Python syntax passed. Runtime qualification remains pending. RC1 incomplete; Android off; no physical changes/binaries or spending ($0).

All four integrated session jobs at 1d534bd/run 47443449785 passed; original ARM64 and x86 GNOME/Lite captures/logs/provenance are now preserved together. Derived short-window memory/CPU and readiness measurements are in hardware/build020-evidence/1d534bd-47443449785/derived-session-metrics.json and docs/build020-performance.md. Complete Lite RSS remains 138.5-141.5 MiB, above target. Scope correction: generic rootfs and standalone switching fixtures verify guest shutdown but do not run offline fsck; account, App Center and candidate/full-installer fixtures do. The current acceptance table is updated; historical pending entries are retained as history. Redundant unchanged-product runs 47446958350/47446958229 and superseded memory run 47445464247 were cancelled, not counted as passes. Corrected memory run 47446958333 and complete-payload installer run 47443004461 remain pending. RC1 incomplete; Android off; no kernel/config/overlay/Android runtime or physical changes; binaries withheld; $0 spent.

Further integrated qualification: ARM64 Lite-initial job 145426812412 at 1d534bd/run 47443449785 also passed four authenticated transitions and negative/positive locking. Both starting modes on ARM64 are now qualified for that integrated userspace payload. ARM64 App Center job 145425159885 at 977ee7a/run 47442957220 passed actual password-authorized installation, launch and removal, native wrong-password rejection/correct unlock, manual metadata refresh, protected-package checks, zero stopped store processes and PackageKit native idle exit. Its exact-name GNOME Calculator search took 181.53 seconds in QEMU; broad-query failures are retained and this is not a hardware-performance claim. Original artifacts/provenance are preserved beside the x86 results.

Rootfs job 145433672977 at 281da6f passed strict repeated archive comparison and actual generic-kernel Lite boot/shutdown; that generic fixture does not run offline fsck. The screenshot-controller correction passed this run; reboot-specific current tests remain pending. The isolated baseline memory experiments failed on both architectures after wrong-password denial; no memory result is accepted. A pending fixture correction logs both setup attempts and retries the real privileged setup operation in a fresh wizard after the negative operation fails, rather than typing into an already-failed operation. It still requires real incorrect-password PAM rejection, failed negative setup, successful correct-password setup and the unchanged native agent PID. No production desktop renderer or authentication policy is changed. RC1 incomplete; Android off; physical binaries withheld; no kernel source/config, overlay, Android runtime or physical changes; $0 spent.

Actual integrated native account/setup qualification passed both architectures at 977ee7a/run 47442956808: ARM64 job 145425159015 and x86 job 145425159575. Both created a real password-protected account through the upstream Cairo-rendered wizard, completed JR setup, rebooted, rejected an incorrect GDM password, accepted the correct password, retained preference/shared-file hashes and remembered exclusive Lite, then shut down for filesystem checks. Original logs, renderer records, provenance and PNGs are preserved under hardware/build020-evidence/977ee7a-47442956808. The precise earlier black-window cause is not proven; this qualifies the deployed native wizard path, not every optional browser/autologin choice.

Integrated ARM64 GNOME-initial job 145426812355 at 1d534bd/run 47443449785 passed four actual authenticated transitions, remembered selection/shared home/exclusive desktop and Escape/wrong-password rejection/correct-password unlock, with clean guest shutdown. This session fixture does not run offline fsck. Original evidence is preserved under hardware/build020-evidence/1d534bd-47443449785/actual-gnome-arm64. The Lite-initial job remains separately pending. Integrated x86 App Center job 145425160137 at 977ee7a/run 47442957220 passed actual password-authorized install/launch/remove, real negative/positive native idle locking, manual metadata refresh, protected-package checks, zero stopped store processes and native PackageKit idle exit. ARM store remains unqualified.

The current candidate-kernel/full-size installer run 47443004461, capture correction and isolated agent memory comparisons remain pending; historical installer passes are not attributed to the newest payload. Superseded duplicate workflows 47445463898, 47443449885 and 47443449771 were cancelled to preserve free runner capacity, not counted as passes. Both component suites at 281da6f passed. RC1 incomplete; Android off; kernel source/config, overlays, Android runtime and physical Chromebook unchanged; physical binaries withheld; $0 spent.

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
