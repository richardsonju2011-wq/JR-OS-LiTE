# Build 015: virtual live installer qualification

Baseline: Build 014 commit `18caf52`. Work in progress; no new VM result is
claimed until the strict kernel workflow completes.

The deployed JR desktop now offers Try JR OS and Install JR OS. Installation
creates a new regular virtual disk file inside the user's persistent
`~/.local/share/jr-installer` directory. It cannot select a block device or
overwrite an existing target. This removes the deployed RAM-backed 64 MiB
restriction while retaining bounded 1 MiB copy buffers. Available filesystem
capacity is checked before copying; actual write failures fail closed.

The GUI displays measured phase throughput and estimated remaining time.
Cancellation removes staged files before publication. Both GPT headers/tables
and the complete destination SHA-256 are verified after copying, before atomic
no-overwrite publication and parent-directory sync. Failed copies can be retried.
A power loss can leave an unreferenced `.jr-install-*` directory; inspect/remove
only that abandoned regular-file staging directory after confirming no installer
is running. Never automatically delete arbitrary files on restart.

## Planned automated acceptance

The ARM64 CI builds a >2 GiB GPT source from a copy of the preserved Debian
archive with the reviewed candidate kernel/modules, patched systemd libraries
and current native JR session. A locked autologin account and test services exist
only in this disposable VM fixture, never the physical candidate. The real GUI
must cancel and clean up, retry a full copy through the deployed persistent
directory, show speed/ETA, and reject an existing target. The test records RSS,
size and post-copy SHA-256.

The resulting regular-file virtual disk boots using the actual compiled kernel,
must map the native JR window, restart the desktop five times, replay runtime
security controls, reboot with a changed boot ID, then power off normally.
The host extracts only the root partition into another regular file for
read-only `e2fsck -fn`. The original live VM repeats the Build 014 stability,
reboot and filesystem checks. No host physical disks are selected or scanned.

This qualifies virtual installation only. Production account provisioning,
physical installation, firmware acceptance, early physical UFS isolation and
production security trust remain separate pending gates. Android stays off;
no physical boot binaries or Stable release are authorized.
