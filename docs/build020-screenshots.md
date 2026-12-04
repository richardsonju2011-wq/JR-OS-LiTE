# Build 020 actual interface captures

RC1 is incomplete. These are original PNGs from executed Linux interfaces, not
mockups. Each evidence directory includes provenance and file hashes. A visible
screen proves that screen was drawn; it does not qualify every operation in its
workflow. Existing captures are retained.

| Capture | Environment and qualification scope |
| --- | --- |
| [JR Desktop / GNOME](../hardware/build020-evidence/2ab70fa-47258739135/current-payload-candidate-kernel-frames/current-gnome-frames/boot-080.png) | 1920×1080, ARM64 QEMU, actual unchanged candidate kernel and complete rootfs; desktop/security boot passed at 2ab70fa. Not Chromebook firmware boot. |
| [JR Lite](../hardware/build020-evidence/2ab70fa-47258739135/current-payload-candidate-kernel-frames/current-lite-frames/boot-029.png) | 1920×1080, ARM64 QEMU, same candidate-kernel qualification. |
| [JR setup review and native authorization](../hardware/build020-evidence/e8ebdb3-47321828521/app-center-amd64/boot-040.png) | 1280×800, x86-64 QEMU; existing-account setup passed. This does not qualify first-account creation. |
| [App Center preparing a real installation](../hardware/build020-evidence/00c6f65-47326979372/app-center-amd64/boot-140.png) | 1280×800, x86-64 QEMU. PackageKit later reported a successful Calculator install and its window launched; removal failed, so the complete store workflow remains unqualified. Missing upstream application preview images returned HTTP 404. |
| [Authenticated GNOME lock screen](../hardware/build020-evidence/c155aed-47328847051/actual-gnome-amd64/boot-300.png) | 1280×800, x86-64 QEMU. Four real authenticated desktop transitions passed; Escape/wrong password denied, correct password accepted. This pass does not waive ARM64 reliability failures. |

[Earlier native Lite component captures](../hardware/build020-evidence/requalification-6075dcb)
include 1366×768 and 1920×1080 Linux/Xvfb windows on both architectures. Those
are component tests, distinct from complete operating-system boots.

New first-account, login/lock, installer, and store completion captures are added
only when the corresponding actual run supplies evidence. Pending jobs and
failure screens are never relabeled as successful qualification. No physical
boot binary or target-hardware compatibility is established by these captures.
