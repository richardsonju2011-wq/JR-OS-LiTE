# Build 020 RC1 review-fix handoff — 2026-12-03

This is an incomplete release candidate, not Stable. Development resumed from
`64126a12dbed3120b25caba1a0dd4dc65cfa21c8` on `build-020`, preserving the existing
Build 020 work. The full Build 019 baseline is `d38d1e9`. There is no new resulting
commit: this session can edit workspace sources but `.git` is read-only. The
authorized GitHub connector also rejected tree creation with HTTP 403,
`Resource not accessible by integration`. No force push or alternate credentials
were used. The resulting workspace files are identified by SHA-256 in the
review bundle manifest. Publishing and new Linux CI are blocked by these access
limits, not by an engineering decision to discard prior progress.

A final read-only local-runtime check also returned `Wsl/E_ACCESSDENIED` from
`wsl.exe --list --quiet`; neither Docker nor QEMU was found on PATH. No runtime
was installed, and no sandbox, service or security setting was changed to bypass
these restrictions.

## Finalized owner preferences

Choose the desktop during first setup; support individual Android application
windows and a full Android desktop; offer graphical and APT terminal application
installation; make login configurable; use manual system updates; choose Firefox
or Chromium during setup with installation allowed later; prioritize maximum
performance. These are recorded requirements, not claims that every preference
is already implemented. Automatic login must remain optional, clearly explained
and authorized. Android stays off at startup. The pasted continuation request is
preserved in `build020-rc1-request.md`.

## Mandatory fixes

| Finding | Implemented change | Evidence and limits |
| --- | --- | --- |
| Appearance configuration | Parse only an object; independently validate the color and wallpaper; ignore malformed/non-string inputs and handle Tk/file/type errors without discarding a valid color | Unit cases cover valid/missing wallpaper, non-string values, invalid color with valid wallpaper, malformed/non-object JSON and valid input. Native Windows Tk confirms independent color handling and actual PNG decoding |
| PNG decoded size | Check the 16 MiB file limit, PNG signature, complete first IHDR, length, CRC, valid image format, nonzero dimensions and a 16,777,216-pixel cap before Tk decoding | Rejected files never call PhotoImage. Validated bounded bytes, rather than a reopened pathname, are passed to Tk to prevent replacement between validation and decoding. The prior wallpaper is replaced only after successful decode. Unit pixel-boundary tests use headers/mocks; they do not allocate a 16-megapixel image |
| Hard-link preflight | Create and link a small probe in the existing staging directory, remove both names, then open/copy the image | Simulated unsupported-link operation proves failure before source opening and complete cleanup. Publication still uses atomic no-overwrite os.link; no rename/overwrite fallback. Actual successful linking is denied by this sandbox and requires Linux CI |
| GUI/headless volatile parity | Compute volatile once in main, preserving persistent-root precedence; pass it to both entry paths and from the real GUI worker to install_image | Tests drive the actual review/start/worker/poll callbacks, with widget/thread doubles for the policy matrix; separate real Tk/thread tests verify both booleans reach the worker. The desktop launcher now also respects an effective persistent root when the volatile variable is empty |

The policy matrix tests nominal 32, 64 and 65 MiB volatile images; 65 MiB and
2,485,125,120-byte persistent images; both environment variables; insufficient
space; and empty effective output roots. Large sizes are simulated metadata at
the real engine's preflight boundary. Accepted cases deliberately stop before
copying. They are NOT actual multi-gigabyte image installations or GPT/hash tests.
The existing genuine Build 015 full-size copy evidence remains historical and
has not been rerun against these changes.

Other GUI caller audit: normal JR desktop/shell launchers execute installer.py
and therefore enter main. `scripts/test_desktop.py` and
`kernel/qualification-gui.py` call launch_installer directly for persistent test
destinations; the API's false default preserves that existing behavior. No
kernel-directory files or kernel implementation were modified. New callers
that represent explicitly volatile storage must pass volatile=True; the GUI
does not independently inspect the environment.

## Current test output

The installed Python 3.12 runtime works directly; the usual WindowsApps alias
does not under the current restrictions. Test temporary files were redirected
into `.jr-tools/review020-tmp` within the authorized workspace.

`JR_TEST_GUI=1 ...python.exe -B scripts/test_review020.py`:

```
Ran 11 tests in 2.580s
OK (skipped=1)
```

Ten tests passed, including real Windows Tk PNG decoding and a real GUI worker
thread. The supported-hard-link integration case was explicitly skipped because
the sandbox denies os.link. This does not qualify Linux, GNOME, Chromebook boot
or full-size copying. Complete actual output is in `review020/native-tests.txt`.

The existing Windows-compatible suites were replayed separately. Thirteen of
seventeen programs returned success, with documented Linux/GUI skips. These
included image inspection, runtime/controller unit tests, ChromiumOS integration
metadata, external-root policy, hardware-report/Obiwan/qualification/collector
fixtures, session fixtures, emulator controller tests, Build 018 controls,
desktop-mode preferences and the new review regressions. They are not new
actual Android boots or Linux security-runtime tests.

Four programs did not pass in this environment:

* `validate.py`: one Windows sandbox PermissionError resolving its temporary
  checkout fixture.
* `test_installer.py`: 8 errors and 1 failure because hard-link creation is
  denied; one symlink case skipped. No safeguards were removed to force a pass.
* `test_desktop.py`: the existing loopback ADB socket test timed out; no Android
  runtime code was changed to work around it.
* `test_guest_profile.py`: three PermissionErrors resolving fixture paths.

Raw results and per-program summaries are in `review020/existing`. A timed-out
first desktop invocation was bounded at 90 seconds; the recorded diagnostic
retry timed out after 20 seconds. Successful historical CI is not substituted
for these current results. `git diff --check` passes.

## Preserved desktop evidence and unresolved qualification

Genuine GNOME Shell/Mutter, compatible Yaru themes/icons, Dash to Dock, GNOME
Settings and Nautilus are already staged by the Build 020 Debian builder. Lite
retains the actual Openbox JR shell, launcher, files/terminal, notifications,
appearance controls, settings and Android controls. Both use the same user home,
applications and runtime profile. Login/first-use mode selection and settings
selection are implemented; full repeated switching is not qualified.

LightDM's actual GNOME capture warned that locking required GDM. GDM replaced
that configuration; warning-free captures and manager/window checks are evidence
of progress, not successful authenticated lock/unlock qualification. All four
latest full-cycle jobs at `64126a1`, run `47098833000`, failed. The inspected Lite
jobs `144226900642` / `144226900701` stop at the greeter command setting
`org.gnome.desktop.interface toolkit-accessibility`, exit status 1. Its captured
stderr must be retained and diagnosed; do not bypass GDM policies or waive the
lock/session assertions. This is a distinct pre-existing desktop-qualification
blocker, not one of the four new review findings.

Verified Lite evidence remains at `d3f575f`, run `47095737180`: actual native
Linux/Openbox captures at 1366×768 and 1920×1080 on ARM64 and x86-64. Shell plus
Openbox RSS was 63,904–66,304 KiB; shell CPU was 0.60–0.76% of one core over about
6.6 seconds. These exclude the X server, external apps and whole-system RAM and
were measured before this review patch. Raw PNGs and JSON are in
`hardware/build020-evidence/lite`. They are native virtual-display captures, not
Chromebook screenshots or browser previews.

Earlier GNOME QEMU samples at `bee4a8e` peaked at 1,172,804 KiB ARM64 and
1,067,168 KiB x86-64 for all test-user processes, with short-window CPU
16.98% / 0.70%; ARM was settling. Launch-to-session-manager readiness was
43.18 / 16.97 seconds. Lite mapped-window readiness was 21.82 / 10.98 seconds.
These are historical LightDM/TCG measurements, not qualified current GDM
benchmarks. GDM's rootless Xorg is additionally counted under the test UID;
cross-display-manager RSS totals are not directly comparable.

The rootfs at `4949e02` repeated byte-for-byte and booted ARM64 Lite in run
`47097275182`:
`eff735fa8cb9a8aa846bd491ba47828ec2f93256b695455e0e95fdc39427b7d1`.
This checksum is NOT the newly modified workspace rootfs; no current RC1 rootfs
was compiled or published. Debian GNOME 48 is not Ubuntu GNOME 46, and exact
Ubuntu 24.04 visual parity has not been established.

## Remaining features and blockers

The full new setup wizard (browser, authorized login configuration, reviewed
performance preferences) and JR App Center are NOT complete. Do not represent
the existing mode chooser as that full setup wizard. Actual setup/App Center
screenshots therefore cannot be supplied. Existing real desktop, settings,
installer and Android-control captures remain available; no screenshots were
fabricated to fill missing features.

Actual historical screenshot index (not newly tested RC1 screens):

* [Lite 1366×768 desktop](../hardware/build020-evidence/lite/arm64/1366x768/desktop.png)
* [Lite 1920×1080 desktop](../hardware/build020-evidence/lite/x86_64/1920x1080/desktop.png)
* [Settings](../hardware/build020-evidence/lite/arm64/1366x768/settings.png)
* [Try / Install](../hardware/build020-evidence/lite/arm64/1366x768/try-install.png)
* [Installer](../hardware/build020-evidence/lite/arm64/1366x768/installer.png)
* [Android controls](../hardware/build020-evidence/lite/arm64/1366x768/android-controls.png)
* [GNOME overview, e52ef59 QEMU](review020/historical-gnome-e52.png): actual
  1280×800 capture from run 47092671885, job 144205420456. This predates the
  JR wallpaper refinements and does not establish session switching or locking.

A lightweight App Center candidate is Debian's packaged Synaptic: it provides
APT browsing/install/remove/update operations and a packaged pkexec launcher.
An authentication agent is required in Lite; Debian's lxpolkit is available for
ARM64/x86-64, while GNOME has its own agent. These were investigated, not
installed or qualified. Production first-user/admin provisioning and safe
updates of the JR-patched systemd stack must be resolved before shipping the
store: a stock systemd replacement must not undo the protected-mount
compatibility fix. No repository, privileged helper or package was silently
added. See the [Debian Synaptic manual](https://manpages.debian.org/trixie/synaptic/synaptic.8.en.html)
and [Debian lxpolkit package](https://packages.debian.org/trixie/lxpolkit).

Android implementation is preserved byte-for-byte. Historical x86-64 AOSP
boot/app/security/stop evidence remains valid for its recorded revisions;
individual-app-window/full-desktop product work is deferred to a separately
authorized pass. ARM64 framework startup, SurfaceFlinger, crosvm/KVM and MT8189
Mali remain unresolved. Android did not start during these tests.

The target is Obiwan Rev 3 / MT8189, SKU 131075. Internal storage is UFS at
112b0000.ufshci, not eMMC. Kernel, firmware, Android runtime and UFS isolation
sources were not changed. Physical boot acceptance, current effective firmware
policy, early/live UFS isolation, peripherals, Mali, power/thermal behavior and
production security remain open. No target settings/storage were touched; no
unqualified physical image or Stable release was produced.

## Independent review and next steps

`review020/focused-review.patch` contains the four findings, desktop caller fix,
new regressions and CI invocation relative to 64126a1, separate from earlier
desktop development. `review020/build020-code.patch` contains the tracked Build
020 diff against d38d1e9 plus the new regression file. Generated handoff artifacts
are excluded from their own patches. The manifest and source snapshots identify
the resulting reviewable workspace. This is ready for independent inspection;
it is not an independent-review approval or a qualified RC1 release.

Restore repository write capability to publish the reviewed patch without a
force push, then run the Linux ARM64/x86-64 component/native suites, actual
GUI/headless full-size virtual installation, cancellation/retry, hash/GPT,
reboot/shutdown/fsck and security regressions. Resolve GDM switching/locking
before accepting desktop qualification. Then implement and validate the full
setup and trusted App Center, including privileged-operation cancellation and
manual-update policy. Keep all hardware gates closed until separately satisfied.

Recommended Build 021 work begins only after RC1 closes these software gates:
production first-user/package-update hardening; the authorized Android window
integration/ARM64 guest investigation; and evidence-led hardware qualification.
Do not carry unfinished RC1 work into a Stable designation.

Total expenditure: **$0**. No system dependencies were installed, no paid
resources were used, and no physical installation targets were accessed.
