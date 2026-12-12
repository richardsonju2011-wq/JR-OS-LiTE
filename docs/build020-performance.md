# Build 020 measured desktop comparison

Short early-session observations from the same fresh ARM64 kernel/frozen product,
run 48985559929 (TCG, not physical hardware or steady idle):

| Profile | Desktop RSS | Display server RSS | Other user processes RSS | Desktop CPU, one core | Session-launch to readiness detection |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lite | 80,984 KiB | 101,724 KiB | 70,972 KiB | 1.08% | 18.16 s |
| GNOME | 702,144 KiB | 98,704 KiB | 612,840 KiB | 59.44% | 50.43 s |

GNOME was sampled just after its native startup barrier; high early CPU is not
an idle-performance result. GNOME Shell includes Mutter in the same process.
RSS sums double-count shared mappings, exclude system services/Android, and are
separate from whole-system available RAM. These are not an optimization claim,
a guaranteed memory bound or full power-on boot timings. Original reports and
`derived-desktop-comparison.json` preserve scope/classification. Recommend Lite
for constrained memory; longer GNOME idle/responsiveness qualification remains open.


Latest current-product measurement: run 48901884572, source 2bbc63a. Both native delayed negative/positive authorization jobs passed. The final short post-authorization window measured:

| Architecture | Desktop RSS (KiB) | Display server RSS (KiB) | Desktop CPU (% of one core) |
| --- | ---: | ---: | ---: |
| amd64 | 102260–102264 | 109768–109768 | 1.564 |
| arm64 | 100188–100192 | 103240–103240 | 2.447 |

Android was off. Other user processes, display-server memory and whole-system available memory are separately recorded in [derived current measurements](../hardware/build020-evidence/2bbc63a-48901884572/derived-current-memory.json). These short TCG observations are not steady-idle or target-hardware guarantees. Earlier x86 post-authorization samples exceeded 100 MiB; this repeat does not establish a reliable upper bound or a new optimization. The older comparative evidence below remains source-scoped. Firefox authenticated reboot now passed both architectures (48906637857); Chromium x86 passed and ARM launch remains open.

The final stock-password-icon experiment passed both functional jobs (9a0173e, run 48629571112; 149449492950 x86 / 149449493577 ARM), but did not improve memory. Raster versus baseline post-auth agent RSS: 34,532 vs 34,368 KiB x86, 34,232 vs 33,928 ARM; full desktop: 103,552 vs 102,456 x86 and 100,688 vs 100,268 ARM. Originals/derived comparison preserved. Do not adopt the icon assets as an optimization; they remain experiments. x86 after-use target remains open. Browser reboot persistence, Chromium, complete upgrade path, early candidate splash and production/hardware gates remain open. RC1 incomplete; Android off; physical binaries withheld; no physical changes; no Build 021; expenditure $0.

Both corrected Yaru functional icon trials passed at `da29779`, run 48620805040 (x86 149418225023 / ARM 149418223904), including unchanged delayed native wrong/modal/correct PAM, same-agent PID, D-Bus notification, per-agent environment/actual PNG lookup, shutdown and fsck. This does not establish a memory optimization: agent post-auth RSS increased 34,200→34,408 KiB x86 and 33,960→34,172 ARM. Full desktop changed 102,460→102,224 x86 and 100,348→100,512 ARM; small total differences do not justify attributing a saving to icons. Original evidence and derived comparison are preserved; no adoption. The actual native capture still shows a fallback/missing authentication image. A separate corrected asset trial now supplies the missing canonical dialog-password and the exact gtk-dialog-authentication name used by the upstream native agent from the already installed Evolution Data Server PNG, with exact qualified input SHA, dpkg owner/version and copied upstream copyright. No new downloads, icon invention, agent/PAM binary change or successful memory claim. Syntax checks passed; actual visual/runtime/memory result pending. Data: `hardware/build020-evidence/da29779-48620805040/derived-icon-comparison.json`.

Actual same-archive paired notification-binding boots passed both architectures at `d86f1b1`, run 48612706724 (x86 149389099457 / ARM 149389098644), including unchanged 30-second delayed wrong-password/native-modal/correct-password PAM, same native agent PID, real shell D-Bus notification delivery, natural shutdown and fsck. Archive, selected kernel and package/emulator stack match between profiles. Full post-authorization Lite RSS changed from 110,248 to 102,588 KiB on x86, and 107,304 to 99,916 on ARM. The x86 below-100-MiB target is still missed by 188 KiB; these are short VM observations, not steady-idle/hardware guarantees. Original captures/maps/reports and derived comparisons are preserved. Production adoption is deferred to a combined payload qualification, avoiding redundant image rebuilds. See `hardware/build020-evidence/d86f1b1-48612706724/derived-paired-binding-metrics.json`.

Fresh actual four-way switching measurements (`f6873c7`, run 48559294430), across five short windows per starting-mode job:

| Architecture / desktop | Desktop RSS, MiB | Display-server RSS, MiB | Desktop CPU, % of one core |
| --- | ---: | ---: | ---: |
| x86_64 / gnome | 685.2–712.6 | 99.5–106.7 | 0.5–4.0 |
| x86_64 / lite | 88.7–89.2 | 96.8–103.6 | 1.5–1.7 |
| aarch64 / gnome | 699.4–713.3 | 94.9–100.7 | 0.0–4.1 |
| aarch64 / lite | 86.4–86.5 | 94.5–100.7 | 2.3–3.0 |

RSS sums count shared pages repeatedly. External user applications/services and whole-system MemAvailable are recorded separately in the original/derived JSON. Android is off. These are short TCG VM observations, not steady idle or hardware measurements; no cross-run improvement is inferred. Session login uses GDM, so these Lite values do not include the later growth caused by an in-session native Polkit authorization prompt; the after-use target remains open. Zero rounded CPU values in sparse short samples do not imply absence of background work. Current Shell layout-complete readiness differs from older protocol-only transition timing; do not compare them as startup-speed improvements. Full data: `hardware/build020-evidence/f6873c7-48559294430/derived-session-metrics.json`.

Read-only native-agent page probes at `724d9ed` passed both actual delayed wrong/correct PAM/fsck trials (run 48560414038). After authorization, librsvg resident pages increased by 4,504 KiB on x86 and 4,096 KiB on ARM; libxml2 increased by 960 and 908 KiB. GTK, text rendering and heap pages also grew. This identifies a profiling lead, not avoidable overhead or a tested optimization. Per-file original accounting and derived deltas are preserved in `hardware/build020-evidence/724d9ed-48560414038/derived-resident-page-deltas.json`. A separate paired full-OS notification-binding trial is pending; no production adoption or additional memory saving is claimed.

Fresh same-archive repeat at `29a4f0d`, run 48547436030, passed native delayed negative/positive authorization and fsck on both architectures. Initial optimized full Lite desktop RSS: x86 90,904 KiB / ARM 88,460 KiB; after authorization: x86 109,968 / ARM 107,176 KiB. The below-100-MiB after-use target remains unmet. Both architectures reproduce their corresponding `8e3f303` archive hashes; selected kernel and package/emulator stack match between the two profiles in this run. Original groups, short CPU samples and derived assertions: `hardware/build020-evidence/29a4f0d-48547436030/derived-paired-metrics.json`. These are QEMU observations, not physical or steady-idle benchmarks; cross-run CPU/startup improvement is not inferred.

Isolated notification-binding experiment at `2ab50ef`, run 48542142107: actual native UI and D-Bus tests passed ARM64/x86-64 at 1366×768 and 1920×1080. Shell RSS fell by about 3 MiB (ARM 2,968–3,000 KiB; x86 3,108–3,148 KiB) in the same built container per architecture. This excludes native authorization/locking agents, Xvfb and whole-system services, so it does not qualify the complete desktop target. Short CPU samples do not establish a CPU improvement. Product sources remain unchanged; no adoption. Full data: `hardware/build020-evidence/2ab50ef-48542142107/derived-component-comparison.json`.

Latest same-runner / same-immutable-archive comparison: `8e3f303`, run 47457888658. Both profiles passed actual delayed negative/positive native PAM authorization and fsck on both architectures. Archive checksums, selected kernel and test stack match within each architecture. Original records and derived groups: `hardware/build020-evidence/8e3f303-47457888658/derived-paired-metrics.json`.

| Lite desktop group (KiB RSS) | x86 baseline | x86 agent-only software | ARM baseline | ARM agent-only software |
| --- | ---: | ---: | ---: | ---: |
| Initial | 144,480 | 91,216 | 142,028 | 88,440 |
| After actual authorization | 163,244 | 110,152 | 160,280 | 107,688 |

The full desktop group includes launcher/session, Openbox, native authorization and locking agents. Xorg, external apps and other user/system services are separately classified in the original JSON; RSS sums count shared pages repeatedly. Android is off. Post-authorization optimized desktop CPU over the short measurement windows: x86 1.53%, ARM 2.91% of one core; these are QEMU observations, not steady-idle or hardware benchmarks, and no CPU/startup improvement is asserted. The below-100-MiB after-use target remains unmet. Earlier cross-run archive variance remains unresolved despite current identical repeated archives.

## Current default-image session comparison — 8e3f303

Both initial modes passed four actual transitions on each architecture (run 47457888571). The following ranges span the short per-session samples from all four jobs. They are warm launch-to-readiness observations, not cold boot or hardware performance. GNOME remains busy during parts of these windows. Display-server and other-user groups exclude system services; Android is off.

| Architecture / mode | Desktop RSS MiB | Desktop CPU % one core | Xorg RSS MiB | Other user RSS MiB | Warm readiness seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| aarch64 / lite | 85.80–86.69 | 1.21–1.49 | 94.48–97.95 | 69.84–70.54 | 9.91–10.16 |
| aarch64 / gnome | 633.69–708.23 | 0.00–95.76 | 90.08–99.69 | 371.66–601.62 | 15.70–20.05 |
| x86_64 / lite | 88.59–89.19 | 1.13–1.74 | 98.20–110.08 | 74.36–75.54 | 7.47–8.06 |
| x86_64 / gnome | 688.61–706.62 | 0.08–117.74 | 98.76–107.32 | 400.27–628.49 | 13.08–15.00 |

Readiness scope: Lite requires its mapped JR window and exclusive Openbox process. GNOME currently requires an exclusive Shell process plus `SessionManager.IsSessionRunning`; this is protocol/session readiness, not a first-painted-frame measurement. The newer ARM keyboard-grab failure remains under investigation. These timings do not qualify visual responsiveness or eliminate that failure.

Raw and derived evidence: `hardware/build020-evidence/8e3f303-47457888571/derived-session-metrics.json`. The isolated same-image authorization comparison above remains the appropriate before/after control; this table does not imply a controlled GNOME performance improvement.

## Historical comparison — source 8a9210d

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

## Integrated session qualification at 1d534bd

All four actual session jobs passed in run 47443449785. Measurements below combine their short native probe windows, including post-switch GNOME activity. They are **not steady-idle or Chromebook benchmarks**, and do not establish a before/after optimization. RSS includes repeated shared pages; desktop includes its native authorization/locking agents and excludes Xorg, external applications and other user/system services. Android remained off. Full groups, samples, whole-system observations and transition timings are retained in [derived data and original logs](../hardware/build020-evidence/1d534bd-47443449785/derived-session-metrics.json).

| Architecture | Mode | Desktop peak RSS per window (MiB) | Xorg peak RSS (MiB) | Desktop CPU (% of one core) | Session launch to readiness |
| --- | --- | --- | --- | --- | --- |
| aarch64 | lite | 138.5–138.9 | 94.4–97.7 | 1.39–2.91% | 10.05–20.29 s |
| aarch64 | gnome | 616.5–708.8 | 86.2–99.7 | 0.92–105.26% | 18.32–37.58 s |
| x86_64 | lite | 141.2–141.5 | 99.4–104.2 | 1.55–1.79% | 7.75–8.00 s |
| x86_64 | gnome | 686.2–707.3 | 98.5–109.9 | 0.56–114.64% | 13.06–15.05 s |

The complete Lite group remains above 100 MiB. The isolated agent-renderer experiment has not produced an accepted memory improvement. Whole authenticated transitions also include greeter/authentication/probe time and are available separately in the data; they must not be presented as desktop startup alone.

Integrated App Center source 977ee7a passed both architecture workflows. Busy native-store samples were 229,684–338,404 KiB RSS on x86 (127.80% of one core across 5.689 s) and 266,844–312,112 KiB on ARM64 (129.30% across 5.499 s). These short busy windows are not idle benchmarks and exclude PackageKit/desktop/system services. Both stopped-store snapshots had zero processes, RSS and CPU; PackageKit exited natively after its idle interval. Original logs: hardware/build020-evidence/977ee7a-47442957220.

The initial two-attempt native authorization experiment at 1bf0c50 failed on both architectures: both real setup operations reported a request timeout. No memory result is accepted. The pending product fix uses gdbus `--timeout 90` for interactive AccountsService changes, inside the existing 120-second subprocess bound; it changes no PAM/Polkit policy. The actual delayed wrong/correct-password regression is mandatory before accepting either agent profile. GLib documents the [gdbus tool timeout in seconds and its default argument](https://github.com/GNOME/glib/blob/2.84.4/gio/gdbus-tool.c); the precise effect of this fix remains subject to runtime tests.

## Preliminary agent observations and control correction

At baa04cb, both actual x86 delayed-authentication profiles passed: baseline agent RSS 87,392 KiB; per-agent GDK_GL=disable RSS 34,484 KiB. The software profile desktop group was 91,132 KiB initially and 110,700 KiB after authentication, still above 100 MiB after use. However, the independently built rootfs archive hashes differ despite matching package/source inventories. These observations are not a fully controlled causal attribution, ARM qualification or production adoption. The tightened experiment builds one archive per architecture, uses it read-only for both profiles, checks its hash after each VM, and requires identical emulator/kernel package reports and actual kernel hash. New paired results remain pending. File-level report manifests diagnose cross-run archive variance without releasing OS images.

## Matching-image agent qualification at 19bb8b2

All four actual native delayed wrong-password/error-dialog/correct-password tests passed in run 47451323292, including unchanged agent PID and read-only fsck. The independently built archive hashes match per architecture; full package/source checksums, raw process groups and PSS/maps are preserved in [derived data and original evidence](../hardware/build020-evidence/19bb8b2-47451323292/derived-matching-image-comparison.json).

| Architecture | Agent RSS baseline → software (KiB) | Whole desktop initial baseline → software (KiB) | Whole desktop after authentication baseline → software (KiB) |
| --- | --- | --- | --- |
| x86-64 | 87,284 → 34,368 | 144,140 → 90,712 | 163,472 → 110,660 |
| ARM64 | 86,828 → 33,976 | 141,804 → 88,716 | 160,036 → 107,492 |

The optimization is adopted only for Lite's native authorization agent. It avoids that agent's GL/LLVM mappings and leaves desktop/application graphics defaults and authentication policy intact. Default-image integration remains pending. The full after-use desktop remains approximately 105–108 MiB; do not claim the complete below-100-MiB target. These short QEMU windows establish neither hardware performance nor a CPU/startup improvement. The tightened future workflow pairs both profiles on one immutable archive/runner and checks the actual emulator/kernel stack too. Earlier differing cross-run archives remain an open reproducibility issue and are not erased by this later matching pair.

The successful `b778f8e` startup-ordering experiment waits for GNOME 48.7's native layout startup-complete event for the current user/PID before marking GNOME ready. Earlier IsSessionRunning-only timings precede this boundary and must not be compared as equivalent readiness measurements. This corrects a premature test prerequisite; no product startup-speed improvement is inferred. Regular four-way results under the adopted boundary remain pending.
