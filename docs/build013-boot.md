# Build 013 secure kernel boot recovery

Baseline: c9872fe. Build 012 failed before the security service: systemd's
`mount_nofollow` opened `/sys` with O_PATH, then mounted through a proc-fd magic
symlink. The enabled ChromiumOS NO_SYMLINK_MOUNT LSM correctly rejected the
target with ELOOP. It also rejected `/sys/kernel/security`; PID 1 froze.

The kernel had mounted ext4 and executed init without an initramfs. No missing
root driver or filesystem layout was demonstrated. Pre-mounting API filesystems
would not fix later mount/namespace operations. Build 013 therefore rebuilds the
matching Debian systemd shared library, rather than disabling the LSM or adding
an initramfs that hides the first failing mount.

The patch resolves every destination component with Linux openat2 and
RESOLVE_NO_SYMLINKS/NO_MAGICLINKS. It fails closed if this API is unavailable.
Directory mounts run in a synchronous fork worker: fchdir uses the pinned target
and mount(2) receives `.`. Fork keeps the parent's cwd unchanged; no target path
is reopened. Relative path sources are pinned before changing cwd. Non-directory
bind/move targets use open_tree/move_mount, and file bind remounts use
mount_setattr. File bind remounts require nodev/nosuid/noexec: this newer API does
not call the legacy ChromiumOS unsafe-mount hook, so the helper fails closed
instead of providing a route to relax those flags. This intentionally supports
a stricter subset of file bind remount operations. Unsupported file-remount flags fail explicitly. Kernel policy,
module signatures, LSM selection and lockdown remain enabled.

First completed run 46802497712 (fd39d92) reached graphical.target and passed all
mount regressions and kernel enforcement probes, but logind's /dev/kmsg sandbox
failed with EACCES, preventing the native desktop. The revised helper recognizes
read-only, mode-000 inaccessible masks and adds all safe mount flags rather than
rejecting them. Device masks must be 0:0; regular masks must be empty. This never
grants an unsafe remount. A new regression checks a character-device mask remains
unreadable and has readonly/nodev/nosuid/noexec. Other unsafe requests still fail.
Successful desktop startup remains pending the rerun.

The matching 257.13-1~deb13u1 source and build dependencies come from signed Debian
snapshot metadata at 20261130T000000Z. Debian's package build configuration is
used, with tests/docs disabled for the build only. Candidate staging checks the
preserved rootfs's libsystemd-shared version before copying the rebuilt library.
The preserved Build 005 rootfs archive is not modified. Patched-library hashes
and source/patch hashes are recorded separately; this is a development overlay,
not an assertion of a byte-identical complete OS build.

The VM regression executable includes the same helper used by systemd. It tests
ordinary mounts, rejection of final/parent symlinks, rejection of the historical
proc-fd mount by the unchanged kernel, a target renamed/replaced by a symlink
after opening, file bind contents and read-only file bind remount enforcement.
Then the existing signed/unsigned-module, LoadPin, ChromiumOS symlink mount and
unprivileged dmesg tests run. Graphical startup must reach the actual native JR
window. Results remain pending until the candidate kernel runs these tests.

Run the existing kernel container sequence with `kernel/build-systemd.sh` before
`kernel/build.sh`, `kernel/test-qemu.sh` and `kernel/compose.sh`, using the pinned
Debian ARM64 OCI base and a fresh /out volume. The free ARM64 workflow bounds
kernel compilation to four jobs and systemd package compilation to four jobs.
No host installations, physical writes or target settings changes are involved.
Only reports/configs/logs may be uploaded. Android remains off at startup.

Firmware acceptance, actual MT8189 execution, early UFS isolation, complete
userspace confinement policy, root integrity and production key custody remain
separate unresolved physical-release gates even if virtual tests pass.
