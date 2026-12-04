# Build 020 measured desktop comparison

Observed source: `8a9210d`; ARM64 job 145051379223 and x86-64 job 145051379276. Both selected runs passed their full switching/locking tests: the ARM64 run qualified Lite locking, while the x86-64 run qualified GNOME locking. ARM64 GNOME locking remains a separate open gate. These are Debian generic-kernel QEMU TCG sessions with two virtual CPUs and 3072 MiB RAM, not Chromebook measurements. The candidate-kernel and installer evidence is separate.

The table uses only the short windows after warm session transitions. GNOME was still busy during those windows; they are **not idle benchmarks**. Each window lasted about 12-16 seconds. CPU is a percentage of one core and can exceed 100% with multiple threads. RSS sums count shared pages repeatedly and are not PSS or whole-system memory.

| Architecture / mode | Desktop RSS (MiB) | Desktop CPU (% one core) | Xorg RSS (MiB) | Other user services/apps RSS (MiB) | Warm launch-to-readiness (s) |
| --- | --- | --- | --- | --- | --- |
| arm64 / lite | 138.63-138.90 | 2.49-3.03 | 94.62-94.62 | 70.45-70.52 | 21.34-23.63 |
| arm64 / gnome | 618.35-699.50 | 29.74-68.68 | 87.06-87.14 | 367.35-369.92 | 39.30-40.84 |
| amd64 / lite | 141.59-141.94 | 1.65-1.80 | 99.46-100.59 | 75.12-75.14 | 7.85-7.98 |
| amd64 / gnome | 686.71-687.34 | 92.45-94.21 | 100.17-101.31 | 619.52-620.20 | 12.76-13.53 |

Desktop includes the normal authorization/locking/session components. Lite core alone is about 64-67 MiB in its separate component tests; the complete Lite desktop remains above the 100 MiB RSS target. No authentication agent was removed to change that result.

The initial x86 GNOME window, after the longer 90-second settling period, measured 727,236 KiB desktop RSS and 0.71% desktop CPU. It is retained separately in the raw summary; comparing it directly with warm startup activity would misrepresent idle behavior.

Whole-system available RAM and every display-server/other-service CPU window are retained in the [derived JSON](../hardware/build020-evidence/8a9210d-47335995389/measured-session-comparison.json) alongside original logs and provenance. Warm readiness is the existing session-readiness marker, not first visible paint. Whole transition timings include automated greeter/password/selector interaction and are not startup benchmarks.

Android was not started by these tests. Its unchanged prior x86 runtime measurements remain separate; these results do not qualify ARM Android, KVM, Mali, hardware acceleration or physical-device performance. No claim of improved performance is made without a controlled before/after experiment.
