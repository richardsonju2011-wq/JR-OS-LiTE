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
This failure is superseded by the successful 6113697 rerun below.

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
window. These tests passed on the actual candidate kernel at 6113697.

## Verified results

[Run 46807684406](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46807684406)
tested source `61136974e4e3c7dec0035cd652623acb787cc28a`. Serial evidence confirms
`6.6.141-jr013+`, active graphical.target, started logind, a passing mount regression,
signed-module loading, rejection of unsigned and cross-filesystem modules,
raw symlink mount rejection, unprivileged dmesg rejection and
`JR_DEBIAN_DESKTOP_READY`. The desktop check verifies a mapped native JR window
and active user service; it is not a browser preview. The locked autologin user
exists only in the disposable VM test root, not the composed external candidate.

Fresh compiled/merged keyboard and audio overlays, UFS binding/disabled status,
offline vboot signature verification and GPT inspection passed. A second VM
booted the complete GPT root with the same compiled Image, reached multi-user
and logind, and left the snapshot-backed candidate hash unchanged. QEMU supplies
its own virtual DT and bypasses firmware/FIT execution. These are virtual and
offline results, not MT8189 peripheral or firmware qualification.

Independent source-matched runs passed 73 Python tests on each architecture,
separate browser preview checks, byte-identical repeated rootfs archives and
generic Debian-kernel desktop startup. The preserved Build 005 archive hash
remains `19efaf9f3a5833adbe6965b0806c5701f50eee9bd65d77baf58348ce9dd98bb4`.

The CI kernel build used four jobs, 15,198,004 KiB available RAM and 106,214,480 KiB
free disk. A confirmed cache restore yielded 4,431 additional cache hits and zero
additional cache misses; the kernel step took 182 seconds versus 1,433 seconds
on the cold run. These are compiler measurements. The desktop VM reported
MemTotal 1,955,064 kB and MemAvailable 1,832,452 kB at one sample; this is not
process RSS, a controlled memory benchmark or a physical-device measurement.

[Build 013 prerelease](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-013-review)
publishes reports/configs/hashes after all build/test stages passed. Source,
raw serial evidence and provenance are retained in
[verification.json](../hardware/build013-evidence/verification.json).
No kernel, module, signing key, FIT payload or disk image is distributed.

Design references: [pinned ChromiumOS mount policy](https://chromium.googlesource.com/chromiumos/third_party/kernel/+/0e760c82fdf40d3162b8ddd15cb60a03f8b54c49/security/chromiumos/lsm.c),
[systemd mount implementation](https://github.com/systemd/systemd/blob/v257.13/src/basic/mountpoint-util.c),
[systemd inaccessible-node construction](https://github.com/systemd/systemd/blob/v257.13/src/shared/dev-setup.c).

## Reproduce

Run the existing kernel container sequence with `kernel/build-systemd.sh` before
`kernel/build.sh`, `kernel/test-qemu.sh` and `kernel/compose.sh`, using the pinned
Debian ARM64 OCI base and a fresh /out volume. The free ARM64 workflow bounds
kernel compilation to four jobs and systemd package compilation to four jobs.
No host installations, physical writes or target settings changes are involved.
Only reports/configs/logs may be uploaded. Android remains off at startup.

On an already provisioned ARM64 Linux Docker builder, from this checkout:

```sh
mkdir out ccache
BASE=docker.io/library/debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/kernel/build-systemd.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" -v "$PWD/ccache:/ccache" "$BASE" /bin/bash /input/kernel/build.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/kernel/test-qemu.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/kernel/compose.sh
```

Use the public ARM64 workflow if no such builder is already available; the
ThinkPad is not required to compile this kernel. Do not upload the output tree:
it includes transient private signing material and unqualified boot binaries.
Only the compiler cache is eligible for caching. Fresh keys prevent byte-identical
kernel reproduction; generated disk identities also differ. Repeated rootfs
archives, source/config/tool inputs and per-run checksums have separate evidence.

Firmware acceptance, actual MT8189 execution, early UFS isolation, complete
userspace confinement policy, root integrity and production key custody remain
separate unresolved physical-release gates even if virtual tests pass.
The version-matched library overlay also needs a reviewed package/update path
so a later Debian upgrade cannot silently replace the compatibility fix.
