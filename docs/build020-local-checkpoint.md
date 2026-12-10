# Build 020 continuation checkpoint — 2026-12-10

RC1 remains incomplete. Latest published source: `b80f76ad3589a85c4898a1df14e46080dd515419`. No Build 021, physical changes or expenditure ($0).

## Completed CI at the published source

Read-only GitHub job results confirm both component suites (48633082870), native desktop component captures (48633083338), strict ARM64 rootfs repeat/native Lite boot (48633083072), all four authenticated session/locking jobs (48633083040), both first-account/setup/reboot jobs (48633082859), and both paired native authorization/memory jobs (48633083039) passed. Session-switch fixtures do not run offline fsck.

Run 48633601836, job 149463840035, passed both current complete-payload candidate-kernel boot and actual full-size installation steps. The historical redundant installer step was intentionally skipped. Reports uploaded; no physical binary was released. Exact installer digest and detailed measurements still require importing the original report artifact, rather than borrowing earlier image results.

Installed default-renderer Firefox passed x86 job 149461980181; ARM job 149461979421 installed successfully but failed the real setup deadline. Calculator passed x86 job 149461974247; ARM job 149461974983 failed its UI deadline although the native PackageKit transaction subsequently reported success after 555480 ms. These are failures, not accepted ARM passes.

Paired native-agent measurements in run 48633083039 show deployed-profile post-authentication desktop RSS 102704–102708 KiB on x86 and 100020 KiB on ARM. Display-server and other-user processes are excluded from those desktop sums. These short QEMU samples do not establish a reliable cross-platform below-100-MiB acceptance result or physical performance improvement.

## Local engineering changes, not yet published or Linux-qualified

`scripts/package_policy.py` replaces repeated APT-cache and per-package subprocess checks with one bounded, read-only dpkg query. Exact versions, held selections, installed/error states, completeness and the protected accessibility binary hash are required. Duplicate, unknown, missing or malformed rows fail closed. Package selections, authentication and update pins are unchanged. This removes unnecessary work; it is not yet proof that the ARM setup timeout is fixed.

`scripts/test_package_policy020.py`: three local tests passed; the actual Linux dpkg format test skipped on Windows. Linux CI includes the new test. Changed Python syntax remains separately checked.

The actual transaction fixture receives a finite 900-second post-click deadline; the App Center-only guest bound is 2700 seconds, workflows 55 minutes. Native GUI/PAM/lock/installation/removal assertions are retained. Existing recorder capacity is 600 frames at a five-second interval, exceeding the 2700-second guest bound; no capture-loop modification is needed. No unsafe filesystem synchronization optimization is restored.

Prepared native GTK icon diagnostics remain experimental and unexecuted. Earlier icon replacements were not adopted because measured memory did not improve. Preserve those source-scoped results.

## Publication blocker and next action

Automatic approval review could not complete the pending publication command because its usage allowance was exhausted. The command did not execute; this was not a finding that the operation was unsafe. Do not bypass approval or purchase credits. Local changes are preserved unstaged. Once review access returns, inspect the diff, perform normal authorized commit/push, then qualify the affected ARM setup/browser and App Center paths plus the new package guard on both architectures. Do not rerun unrelated passed builds without a source-specific reason.

Android remains off at startup. Kernel, overlays, Android runtime, firmware, security settings and Chromebook storage are unchanged. Physical images remain withheld. Existing genuine screenshots and their checksum ZIP remain available under `docs/screenshots/` and the preserved evidence directories.


Publication retry: authorized Git fetch and final Bash syntax check succeeded; origin/build-020 has no commits beyond the local baseline. Package-policy tests passed three tests with one Linux-only skip. The earlier approval-service interruption is historical; normal publication is being retried without bypass or force-push. New Linux/runtime results remain pending. RC1 incomplete; $0 spent.
