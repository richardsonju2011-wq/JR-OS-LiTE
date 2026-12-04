# Build 020 resumed checkpoint

Published baseline: 78f99c4. RC1 remains incomplete. Budget spent: $0.

All four actual GNOME/Lite session jobs at this source passed on ARM64 and
x86-64: 144800010295, 144800010666, 144800010694, 144800010686. Both component
suites and repeated ARM64 rootfs/native Lite boot also passed. Account creation
and complete App Center transactions failed and are not qualified.

The unchanged candidate kernel and complete Debian ARM64 payload passed both
desktop boots and enforcement controls in job 144792609038, run 47258739135,
source 2ab70fa. Original reports/PNGs and a serial-log-derived summary are in
hardware/build020-evidence/2ab70fa-47258739135. Independent rootfs builds matched
SHA-256 157c7678211163207bc2e1bc20d97166e5e39a4848349cd1e3aaa87a454549d2.
The candidate VM clock falls back to an earlier date; target RTC/time synchronization
is not qualified. Screenshots are unmodified, including their displayed clocks.

The remaining GTK 4 test failure was measured directly: Next was reported at
screen coordinates (33,17), while its actual window was elsewhere. Native
AT-SPI activation/focus now replaces coordinate clicking for these test widgets,
with visible/actionable state, identity and tree-path checks. Passwords still
travel through keyboard stdin; no account/PAM/package-install backend is bypassed.
The normal optional Skip button is supported; account/password completion remains
mandatory and verified. These corrections require live CI qualification.

The new disposable complete-payload installer test uses the actual compiled
candidate, preserved keyboard/audio overlays and UFS isolation, genuine signed
FIT/GPT construction, and the current rootfs. It attempts the real 2,485,125,120-byte
GUI cancellation/retry/copy, checksum, copied-image boot, restarts/reboot and fsck.
It fails if the complete payload cannot fit rather than substituting a test image.
No binaries, signing keys or physical targets are published/accessed. Kernel
qualification helper changes are test-only; kernel source/config and Android
runtime remain unchanged. The previously passed full-size legacy-rootfs test
does not qualify this new complete-payload test.

Include genuine PNGs with each verified visual change. Nonvisual security/build
changes are documented with logs; do not manufacture screenshots for them.
Physical firmware, storage, signing and hardware gates remain in force.

## Follow-up

Follow-up at e8ebdb3: native GTK actions now advance initial setup through Welcome, keyboard and privacy on both architectures. It reaches the required Time Zone page; the driver now selects New York through its real search UI. App Center still fails a large accessibility-tree probe; transaction probes now request controls only and retain timeout cleanup. These fixes await CI. The complete-payload installer job 145002994247 is compiling the unchanged kernel; no installation result inferred. Capture-enabled installer/live/copied-disk PNG collection is prepared. RC1 incomplete, Android off, physical gates unchanged, expenditure zero.

Latest native diagnostics: GTK actions advance account provisioning, but the timezone entry does not implement AT-SPI GrabFocus. A pending driver correction selects focusable fields, falls back to ordinary Tab navigation and verifies real focus. Pending GDM probing skips unrelated GSD/portal trees; App Center retries timed-out read-only probes within its existing overall deadline and process-group cleanup. Genuine setup-review/authentication PNG and catalog progress capture are preserved under hardware/build020-evidence/e8ebdb3-47321828521. Existing-account setup passed; full account creation and package transactions remain unqualified. RC1 incomplete, Android off, physical gates retained, budget zero.

Latest full-payload installer job 145002994247 failed before copying: the new fixture omitted the compiled overlay-build keyboard reference required by the strict validator. The reference directory is now populated from unchanged compiled overlays; validation is not weakened. Pending App Center test fixes submit Install once, permit only a distinct removal confirmation, and prioritize native password-agent widgets rather than repeatedly traversing the whole store. Earlier native setup focus fixes and genuine screenshots remain preserved. No new installer or package-transaction pass is claimed. RC1 incomplete; Android off, physical binaries withheld, budget zero.

Native setup at cdc57a0 passed timezone selection and reached About You. Its test still filled fields in coordinate order, which is invalid for GTK4 local bounds; pending correction identifies Full Name and Username by actual accessible labels/parent labels. Both native probes now explicitly use the accessibility address returned by the real session bus, avoiding inherited/X11 address selection. Lite and the disposable launcher preserve actual desktop identity for backend selection. These are pending Linux qualification, not account-creation or reliability passes. The corrected full-payload installer/capture job is 145020547476 at 00c6f65 and remains pending. RC1 incomplete, Android off, no physical changes or spending.

Source c155aed is published and both architecture component suites plus repeated ARM64 rootfs/native Lite boot pass. At source 00c6f65, actual x86 App Center installation of gnome-calculator completed through one native password dialog and PackageKit reported success; the real application window launched, but removal failed because the reopened details view still showed Install. Preserved unmodified screenshots/logs: hardware/build020-evidence/00c6f65-47326979372/app-center-amd64. Both architectures passed existing-account setup/native authorization and actual catalog cancellation/retry/refresh at that source. Pending test corrections navigate the catalog application identity, wait for actual PackageKit idle after dpkg state changes, and limit store accessibility traversal to the store. ARM first-account c155aed reaches About You; its Username is a combo containing an editable child, now resolved after Full Name populates it. No complete first-account or install/remove pass inferred. Full-payload installer job 145020547476 remains active; no result inferred. Local App Center tests: seven passed; changed Python syntax passed. RC1 incomplete; Android off, kernel/config/overlays/Android runtime unchanged, no physical writes or firmware changes, physical binaries withheld, expenditure $0.

At c155aed both x86-64 actual-session jobs passed four authenticated GNOME/Lite transitions and their negative/positive lock controls. ARM GNOME logout and GDM accessibility still fail intermittently; RC1 remains incomplete. Original passing x86 and failed ARM captures/logs are preserved in hardware/build020-evidence/c155aed-47328847051; genuine screenshot index is docs/build020-screenshots.md. Both architecture component suites and repeated ARM rootfs/native Lite boot pass again at 261b212. ARM onboarding at 261b212 fails before account fields in its broad accessibility read; pending fixture narrows to Initial Setup and bounds each accessibility read to 60 seconds within existing overall deadlines. Latest x86 store attempt timed out while an actual dependency install was progressing; pending fixture gives a submitted transaction a separate 600-second bound and avoids native Quit while transaction state is active/unknown. App Center VM is bounded to 1500 seconds with five-second original captures; no backend authorization bypass. Candidate-kernel complete-payload boot step passed in job 145020547476; its actual full-size installer step is still running. No install, first-account or current ARM switching pass is inferred. Shell/Python syntax and seven local catalog/lifecycle tests passed. Kernel/config/overlays/Android runtime unchanged; Android off; no physical changes or binary release, no Build 021, expenditure $0.

Native x86 first-account setup at 261b212 successfully filled Full Name/Username and advanced to Password, proving the combo fix. It then stalled because GTK4 Password entries expose generic text roles, not PASSWORD_TEXT. Pending driver identifies the actual Password/Confirm Password editable labels without reading contents or revealing passwords; native policy remains unchanged. Evidence: hardware/build020-evidence/261b212-47330123937/first-account-amd64. No account-creation pass inferred. RC1 remains incomplete; Android off; kernel/config/overlays/Android runtime unchanged, no physical/firmware changes or expenditure.

GTK 4 role reference: https://raw.githubusercontent.com/GNOME/gtk/4.18.6/gtk/gtkpasswordentry.c (Accessibility documentation).

Added pending actual first-account reboot qualification: only after native account creation and JR setup succeed, a disposable root-owned marker records boot ID and hashes of setup/mode/shared-user-file state. The VM then performs a real guest reboot, verifies the boot ID changed, requires wrong-password PAM rejection followed by correct-password GDM login, checks exclusive remembered Lite, unchanged preference/file hashes and manual-update/password-login settings, and shuts down for read-only fsck. No plaintext password is saved in the marker; the existing random fixture secret remains disposable and excluded from reports/rootfs releases. This is test-fixture code only and has not passed runtime qualification yet. Python/Bash syntax passed. RC1 incomplete; Android off; kernel/config/overlays/Android runtime unchanged; no physical modifications, binary release or spending ($0).

Complete-payload actual installer job 145020547476/run 47326980259/source 00c6f65 passed: 2,485,125,120-byte GUI cancellation/retry/copy, matching source/copy SHA256 a5fabe886e1a3e28704cb2ab42667808c113763d087f5024cab7b085829fa5c7, installer RSS maximum 45,140 KiB, 61 stability samples/750.735 seconds, five desktop restarts per disk, actual live/copied disk reboots, positive/negative security replay and read-only fsck. Independent rootfs job 145020535881 repeated byte-identically and matches the kernel job archive SHA256 3337720be0be5ecf4c5cf70d1c56b80f7095bd26f18138b26e33c44be014e4ca. Research signature/GPT/keyboard/audio/offline UFS checks passed; direct-kernel QEMU does not qualify firmware boot or physical isolation. Reports/original PNGs are in hardware/build020-evidence/00c6f65-47326980259. Actual copied-disk desktop screenshot is preserved; late display-inactive captures do not qualify visible installer images. Plymouth exits 69 in this candidate-kernel fixture and remains unresolved. Native x86 first-account/JR setup job 145039902323 at 81bedd0 passed, including on-disk completion and fsck; its real reboot/authentication extension remains pending. ARM store still times out reading its search tree; pending probe prunes hidden GtkStack pages without accepting hidden controls. RC1 incomplete, Android off, kernel/config/overlays/Android sources unchanged, no physical changes/binaries/Build021 or spending ($0).

ARM native first-account/JR setup job 145039901944 at 81bedd0 passed too; both architectures now have actual account creation, password setup, JR setup, on-disk completion and clean-shutdown/fsck evidence. The new real-reboot/password/persistence tests remain pending. ARM Lite-initial session job 145038894958 completed three real authenticated transitions before the 900-second VM limit; it is not a four-transition/lock pass. Pending fixture raises only switching to a finite 1500-second TCG window/four-second captures. GNOME-initial job 145038894574 still stalls on logout; Settings is moved into the normal user scope, and read-only client IDs/app IDs are logged to identify the exact unresponsive client without forced logout. Candidate-only Plymouth debug logging preserves its original command/security policy; matching Debian 24.004.60 source SHA256 f3f7841358c98f5e7b06a9eedbdd5e6882fd9f38bbd14a767fb083e3b55b1c34 shows several possible exit-69 paths, so no cause/fix is inferred. Boot-only kernel CI can now explicitly skip the already-passed full-size installer. Shell/Python syntax passed. RC1 incomplete, Android off; kernel/config/overlays/Android runtime unchanged, no physical changes or released binaries, expenditure $0.
