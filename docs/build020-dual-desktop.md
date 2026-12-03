# Build 020 dual desktop implementation (qualification active)

Baseline: d38d1e9 / Build 019. Work continues on build-020. This is not a
qualified Build 020 release. No physical binary, firmware/storage change or
spending is authorized or performed. Android remains off at startup.

JR Lite uses the preserved Openbox/session shell. JR Desktop launches genuine
Debian GNOME, not a Tk imitation. Debian 13 packages GNOME 48; Ubuntu 24.04
uses GNOME 46. Compatible Debian Yaru, User Themes and Dash to Dock are used;
exact Ubuntu 24.04 visual parity is not yet verified or claimed. Ubuntu package
binaries are not mixed into Debian. The same home, application directories,
NetworkManager/PulseAudio services and Android profile are used by both modes.

The official JR login entry launches a graphical mode selector. It highlights
the remembered choice; Enter accepts that choice, with Lite the first default.
The first login uses the same selector. JR Settings and the installed desktop
mode settings application save the next choice and offer an explicit logout
after warning users to save their work. No mode switch starts another window
manager inside the running desktop. Canonical preference is an atomic user
configuration file, independent of display-manager rewrites of .dmrc.

GNOME stops the Lite user shell service before its session manager starts;
Openbox retains ownership of Lite session lifetime. Real complete-session
logout/login reliability and absence of residual GNOME services in Lite still
require qualification. The explicit jr-lite entry is a disposable VM fixture,
not the default production login path. Existing legacy candidate composition
does not automatically add GNOME packages to the preserved Build 005 archive;
the new dual-desktop payload must use the fresh rootfs builder.

Local preference/preservation tests pass, and preceding component jobs passed
on ARM64 and x86-64. An actual GNOME Shell container attempt loaded Mutter 48.7,
then failed in LoginManagerSystemd because the container has no system
bus/logind. That is a failed probe, not a functioning GNOME desktop. No fake
logind service or relaxed sandbox is substituted. The container compositor
probe is now manual-only to avoid repeating an unsuitable environment.

Actual LightDM/GNOME and Lite QEMU boots passed the session-manager/mapped-window
probes on both architectures at bee4a8e (run 47022639403). Raw captures show
GNOME Shell with a left dock and Yaru icons, including a security warning:
GNOME cannot provide screen locking through LightDM. This disqualifies that
configuration. The implementation now uses GDM, with normal authenticated
production login. Autologin and a random disposable password exist only in the
temporary VM fixture. Replacement GDM boots and actual password-authenticated
logout/login mode cycles are being tested; they are not yet qualified.

Initial measurements are retained in
hardware/build020-evidence/initial-vm-measurements.json. These sum RSS for all
test-user processes (not PSS or whole-system RAM), using 3 GiB/two-vCPU TCG VMs
and a generic Debian kernel. They are not Chromebook measurements. Lite peaks
were 105196 KiB ARM64 and 109808 KiB x86-64; GNOME peaks were 1172804 KiB ARM64
and 1067168 KiB x86-64. Short-window CPU was respectively 3.56%, 1.40%, 16.98%
and 0.70% of one core; ARM GNOME was still settling. Launch-to-session-manager
readiness was 43.18/16.97 seconds for GNOME ARM/x86 and launch-to-mapped-window
21.82/10.98 seconds for Lite ARM/x86. These exclude firmware, kernel boot and
login. They justify recommending Lite; they do not qualify screen locking,
warm switching, complete application readiness or hardware performance.

Full-session switching tests use the actual GDM greeter, normal PAM password
authentication, the official remembered-mode Tk selector and real session
logout. They require unchanged boot ID, shared home-file contents, no competing
window manager, and no GNOME session/settings/indexing processes left in Lite.
GNOME locking is additionally tested for active lock and refusal to unlock on
unauthenticated Escape. These checks must pass before release qualification.
Exact Ubuntu 24.04 parity and complete JR-settings integration in GNOME remain
unqualified; Debian GNOME 48 and Ubuntu GNOME 46 differ.

Relevant source: scripts/desktop_mode.py, debian/jr-gnome-session,
debian/jr-mode-session and the shared rootfs package list. Free public CI only.

## Engineering follow-up, 3 December

The native Lite suite passed at d3f575f, run 47095737180, on both architectures
at 1366x768 and 1920x1080. It exercises actual notification delivery, app search,
wallpaper, JR settings, Android controls without starting a guest, installer
window, terminal/file manager and task-list enumeration of a real window with
WM_CLIENT_MACHINE removed. Raw images and reports are in
hardware/build020-evidence/lite; provenance is in lite-verification.json.
Shell plus Openbox RSS was 63904–66304 KiB; Python shell CPU was 0.60–0.76% over
about 6.6 seconds. These short container samples exclude the X server, external
apps and system memory. The installed installer engine remains byte-identical
to Build 019, Git blob 3ec778737aa5645ce9d58ab7e32f63d4fef3084e.

The e52ef59 GDM tests passed GNOME readiness on both architectures and Lite on
ARM64. The x86 Lite capture showed its interface but the run timed out with
repeated wmctrl list-query crashes; it did not qualify. The new task list uses
xprop and retains existing window activation controls. Rootless Xorg appears
under the GDM test-user UID (about 105 MiB in one observed sample); all-user RSS
therefore includes an X server that the earlier LightDM samples excluded.

Actual complete login cycles remain pending at c7f9d39/run 47095895863. First
blind input preceded greeter readiness; a later accessibility probe failed to
connect to its assumed bus. The revised probe reads the actual compositor's
display, authorization and private session bus. No mock bus, authentication
bypass or relaxed security policy is used. Superseded failed probes were
cancelled after collecting diagnostic evidence. A GUI boot alone cannot qualify
logout/login reliability or authenticated locking.

The ccc8cd5 ARM64 repeat rootfs build was byte-identical (47093417456):
59d6349ee15d6fa7c2d6f5a7640e665a2e4622196b98c028016da3828eea0460.
Later source/package changes require their own repeat results. New accounts
must reach JR's selector without relying on obsolete GDM DefaultSession keys;
upstream package session entries are preserved using dpkg-divert. GDM's remote
login is disabled in the image. Normal production login is authenticated;
the random password/autologin fixture is never included in the rootfs archive.
