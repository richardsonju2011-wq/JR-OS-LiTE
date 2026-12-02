# Build 015 - verified virtual live installer

Verified source `1ee58f19c3485a12e6ff1c5cb7ae618e32ac06b5`, baseline `18caf52`.

The deployed installer now streams to persistent new regular-file virtual disks instead of a 64 MiB RAM-backed workspace. A native GUI installed 2,485,125,120 bytes, cancelled/cleaned up/retried successfully, displayed speed/ETA and verified GPT plus post-copy SHA-256. Maximum sampled installer RSS: 44,984 KiB in a 1 GiB VM.

The installed disk booted the actual compiled ARM64 kernel into the native JR desktop, passed five desktop restarts, a real reboot/security replay and clean shutdown/read-only fsck. The live VM passed five restarts, 61 samples/650.16 seconds (desktop RSS 29,700 KiB), reboot and fsck. Resolved configs match Build 014 exactly; fresh overlay/UFS/FIT/GPT checks passed. Separate rootfs repeat/native-desktop and ARM64/x86-64 component jobs passed.

[Kernel/installer CI](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46892785155). See docs/build015-installer.md and hardware/build015-evidence/verification.json on build-015.

Reports/configs/checksums only. VM-only locked test login is not production account provisioning. Physical installation, firmware/FIT acceptance, early physical UFS isolation and production security remain unqualified. No physical boot binary or Stable release. Android off; budget $0.
