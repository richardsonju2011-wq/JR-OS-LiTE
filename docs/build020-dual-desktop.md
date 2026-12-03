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
