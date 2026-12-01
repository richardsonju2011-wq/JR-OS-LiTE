JR OS Lite Build 010 — v1.0 RC1 preparation reports.

This is a reports-only prerelease, not v1.0 Stable or a qualified boot image.
The desktop adds first steps, an explicit Android requirements check, and a
review step before copying an image to a new ordinary file. The pinned Debian
rootfs archive is preserved; updated JR files are staged into the candidate.

Kernel qualification and target isolation remain blocked on stock evidence,
a reviewed kernel rebuild and runtime/hardware testing. Current dev_boot_usb=0
is preserved. Generic QEMU tests do not execute the MT8189 FIT or validate actual
Chromebook peripherals. No boot binaries, firmware or Android guest are released.
