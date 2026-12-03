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

Actual LightDM/GNOME QEMU boots on ARM64 and x86-64 are configured in
gnome020.yml; full session, Yaru/extension appearance, resource/startup
measurements, switching and screenshots remain pending. A compositor-only
ownership timestamp is not full desktop startup time. No new GNOME performance
results are claimed. Lite measurements from Build 019 remain historical.

Relevant source: scripts/desktop_mode.py, debian/jr-gnome-session,
debian/jr-mode-session and the shared rootfs package list. Free public CI only.
