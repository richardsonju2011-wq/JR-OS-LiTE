# BARLA physical boot diagnostics — not a boot fix

The original Developer Preview has a reported physical live-boot failure on
AMD BARLA with existing MrChromebox UEFI. GRUB and Linux start; the last visible
PDLOG disconnect messages do not identify the failing component. Local ISO
checksum verification and the result of the latest DD-mode USB test are pending.
Publication of the original preview remains on hold.

The original **Live boot diagnostics (virtual qualification)** entry runs a
read-only self-test which intentionally powers off after its final checks.
Power-off alone is not evidence of a crash or a successful physical qualification.

## New diagnostic image

`JR-OS-LiTE-x86_64-BARLA-Diagnostic.iso` preserves the exact Debian kernel,
configuration, original initramfs drivers/firmware and protected authentication
and live-storage files. It adds observation scripts and fresh ISO boot metadata.
It does not install firmware, change kernel settings/security policy, blacklist
drivers, enable Android, mount internal storage or write diagnostic logs to disks.
It is unsigned at the bootloader chain and does not qualify Secure Boot.

The first two menu entries stay powered on:

1. **BARLA text diagnostics** starts the normal multi-user target with a visible
   text console and no graphical desktop. Plymouth is omitted only for this
   diagnostic boot. Native login protections remain; no root shell is opened.
2. **BARLA graphical startup trace** starts the original graphical services with
   the same logging and no Plymouth display. This is a diagnostic comparison,
   not a forced-X11 workaround or a claimed fix.

An unchanged original-startup control and clearly labeled automated VM test
entries are also present. Do not select a VM power-off entry for physical triage.

## What to report

Verify the diagnostic ISO against its own **BARLA-diagnostic-SHA256SUMS**; it is
different from the original9898bab7 image. Use only an explicitly approved
disposable external USB; never choose internal eMMC as a flashing destination.
No physical write is performed by the development workflow.

First photograph the text diagnostic screen, especially these markers:

Before booting, check that the **filename contains `BARLA-Diagnostic`** and that
GRUB offers **BARLA text diagnostics** as its first entry. A menu starting with
**Try JR OS Lite** belongs to the original preview. Disconnect other JR live
media so identical live-volume labels cannot select the wrong USB filesystem.

| Last marker | Observed boundary; not an automatic root-cause conclusion |
| --- | --- |
| `init-top` | Initramfs execution started. |
| `init-premount` / `live-premount` | Before live-medium discovery/root mounting. Label resolution is displayed. |
| `live-bottom` / `init-bottom` | Live-root mounting returned. Overlay/live mount types are displayed. |
| `systemd-observer-started` | Execution switched into the real live root and systemd started the observer. |
| `JR_BARLA_TRACE_COMPLETE` | Bounded read-only snapshots completed; the system remains on. |

Snapshots show active/pending startup units, mounted paths/types, relevant
drivers, framebuffer and recent display/firmware errors. They do not read entry
contents or passwords. Logs stay in volatile `/run/jr-boottrace.log`; nothing is
automatically saved to USB or eMMC.

If text diagnostics complete, test the graphical-trace entry and photograph its
last stage. This comparison can distinguish live-medium/initramfs failure from
display-manager, firmware/graphics or splash handoff problems. Do not change
firmware, Secure Boot, device-management or internal storage settings. If the
firmware rejects this image, stop rather than disabling protections.

Actual physical compatibility and the root cause remain unqualified until these
results are obtained. Prior VM/EFI successes remain valid only for their tested
scope. The new image must pass its own VM boot/isolation checks before private
diagnostic staging; it is not a public RC1 release.

The original849,463,296-byte ISO has now been locally SHA-256 verified by the
owner. Download corruption is ruled out for that file, but physical USB write
integrity is separate. Etcher's writer-process failure is not, by itself, proof
of an ISO structural defect. Diagnostic qualification includes GPT primary/backup
header and table CRCs, nonoverlapping ranges, ISO9660 bounds/label, El Torito
checksum/BIOS/EFI entries, matching EFI partition extents, read-only FAT checks,
and actual raw virtual-USB boot. These do not certify Etcher or a physical USB.
