# Build 015: virtual live installer qualification

Baseline: Build 014 commit `18caf52`. Verified source: `1ee58f19c3485a12e6ff1c5cb7ae618e32ac06b5`.
[ARM64 kernel/installer run](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46892785155) passed.
[Reports prerelease](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-015-review);
provenance and raw serial/configs are in `hardware/build015-evidence`.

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

## Verified results

The ARM64 CI builds a >2 GiB GPT source from a copy of the preserved Debian
archive with the reviewed candidate kernel/modules, patched systemd libraries
and current native JR session. A locked autologin account and test services exist
only in this disposable VM fixture, never the physical candidate. The real GUI cancelled and cleaned up, retried a full copy through the deployed
persistent directory, displayed phase speed/ETA and rejected an existing target.
The copy contained 2,485,125,120 bytes; its SHA-256 was
`206249ad0ee58b555957e789550c42a5cef854b5f66e2c38e069705a8a31b982`.
Maximum sampled installer-process RSS was 44,984 KiB in a 1 GiB guest.

The resulting regular-file virtual disk boots using the actual compiled kernel,
mapped the native JR window, restarted the desktop five times, replayed runtime
security controls, rebooted with a changed boot ID, then powered off normally.
The host extracts only the root partition into another regular file for
read-only `e2fsck -fn`; all five passes completed with exit status zero. The live
VM also passed five desktop restarts, 61 samples over 650.16 seconds (desktop RSS
29,700 KiB throughout), a real reboot/security replay and clean shutdown/fsck.
Both resolved configs exactly matched Build 014. Fresh keyboard/audio overlays,
UFS mapping/isolation, offline FIT signature and GPT startup passed. Separate
source-matched runs passed 81 component tests per architecture (one Windows-only
skip) and repeated rootfs byte comparison plus generic-kernel native desktop. No host physical disks are selected or scanned.

This qualifies virtual installation only. Production account provisioning,
physical installation, firmware acceptance, early physical UFS isolation and
production security trust remain separate pending gates. Android stays off;
no physical boot binaries or Stable release are authorized.

## Reproduce without physical targets

Use the pinned Debian OCI image in `.github/workflows/kernel.yml`, mounting the
checkout read-only at `/input` and a fresh disposable regular-file workspace at
`/out`. Run `kernel/build-systemd.sh`, `kernel/build.sh`,
`kernel/test-qemu.sh`, `kernel/compose.sh`, then `kernel/test-extended.sh` in
that order through the workflow. The build caps concurrency at four jobs and
2 GiB RAM per job, checks disk headroom and caches compiler objects only. This
run observed 15,172,744 KiB available RAM and 106,680,512 KiB free disk before
compilation. Do not run VM-only reboot/poweroff test programs on the host.
Never substitute a physical block path for any image-file argument. Published
assets contain reports/configs/checksums only; ephemeral signing keys and boot
binaries are not uploaded or cached. Fresh module keys mean signed kernel/image
bytes are not claimed reproducible; the preserved rootfs and resolved configs
are verified separately.
