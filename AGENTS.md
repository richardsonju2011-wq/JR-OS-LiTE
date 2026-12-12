# JR OS Lite development

## Owner instructions and scope

Continue Build 020 RC1 from the existing checkout and repair branch `build-020-qualification-fix`. Do not restart, initialize a repository, discard local work, force-push, overwrite remote history, or begin Build 021. Preserve original `build-020` at `ecb42614d77c6b06c545d0e52e67036dfcabfb5b`.

Conserve usage: read this short checkpoint first, then only relevant continuity/evidence. Batch independent checks, use local scripts for repetition, avoid redundant analysis/builds and repeat tests only when affected by a change or demonstrated failure. Continue autonomously where authorized. Spend $0; do not buy credits/services or install ThinkPad system dependencies without approval.

Do not modify Chromebook firmware, settings/security protections or physical disks/internal UFS. Do not bypass permissions, device management or automatic approval. No kernel source/config, overlay source or Android runtime code changes in this pass. Android remains disabled at startup; preserve existing x86 functionality. Keep physical boot binaries withheld until all applicable gates pass.

Target: Obiwan Rev 3 / Skywalker, MT8189 ARM64, SKU `0x20003`, FW_CONFIG `0x42400000`. Preserve standard keyboard/RT5682S/RT1019P overlays and isolation of UFS `112b0000.ufshci` (`ufshcd-mtk`). Firmware permissions after reset are unknown. Do not use crossystem/flashrom probing; earlier diagnostics unexpectedly invoked flashrom.

Publish verified source/evidence normally to the repair branch and verify remote accessibility. This linked workspace currently has detached HEAD; use a normal non-force HEAD:refs/heads/build-020-qualification-fix push after checking remote ancestry, not an absent local branch ref. Maintain PROJECT_MEMORY.md, BUILD_LOG.md, ROADMAP.md, KNOWN_ISSUES.md and README.md. Record real passes/failures/skips/simulations/untested scope. Never infer bootability/hardware compatibility from an image hash or a process PID, or present mockups as OS screenshots. Do not declare Stable without physical validation.

## Active resume — owner usage reset

Owner reset usage and authorized continuing RC1; historical low-usage stop instructions below are superseded. Resume checkpoint 5bdb3bd. Existing installer run49025441151/job150796773549 FAILED after actual final confirmation and initial partitioning, not during authentication. Original evidence imported. PNG172 reports partition failure and sfdisk --force --append /dev/vdb; fdisk is demonstrably installed. Full scrollable backend error was not captured. Fixture-only bounded noneditable/nonpassword native error-text capture added; two local generated-fixture/confirmation regressions pass. Next run must obtain exact backend failure, then fix that cause without weakening confirmation/security. Installed boot/authentication/fsck remain open. Do not repeat passed ISO/kernel gates. $0.

## Low-usage owner checkpoint — current targeted test only

Owner now reports 4% usage remaining: save and commit the checkpoint, preserve evidence, leave existing GitHub Actions active, and stop unnecessary polling. Do not wait on or cancel the remote run in this session. No new builds, purchases, broad regression replay or Build 021. Do not repeat status checks rapidly.

Published HEAD: 35061ac486422dbadc60a7d5408188d33c998cfe, repair branch remotely verified. Both architecture component suites passed run49025436644. Active actual native disk-install retry: run49025441151/job150796773549. Exact source ISO reconstruction passed; actual installation step remains in progress at the latest check. Do not report installation/installed boot passed until completed logs prove it. Workflow always uploads reports/PNGs, never the private source/target disk. If still running when resuming, inspect this run rather than dispatching another. Preserve cee9126/49021551215 native password probes, exact ISO repeat/four-way boots/isolation/shutdown. Source hash e8b2c7ad75ad1b6aa269e4f933984e029b4df149cca4a9d68ac7c81d8dc5e1c7; no image/kernel rerun needed.

Prior retry 7976bcd/49023135966 proved weak rejection, strong acceptance and target summary but failed before confirmation due fixture case mismatch (Install now vs actual Install Now). 35061ac fixes exactly that label; regression rejects wrong casing/disabled button. Original failed evidence and genuine password/confirmation PNGs already published; screenshots ZIP SHA256 b6cfbd70cf6b35ccbbedde30cf9272a3e466a2c31f394d445e5bd8035c9d7a4f. No physical/firmware/security/kernel/Android-runtime changes; Android off; RC1 incomplete; boot binaries withheld; $0.

Exact next tasks: (1) On the next authorized resume, check run49025441151/job150796773549 once; do not dispatch a duplicate. (2) Inspect completed logs for final confirmation, real installation, installed BIOS/GDM boot and fsck separately; mark only demonstrated gates passed. (3) Preserve original reports, hashes and genuine PNGs; if failed, diagnose its exact failure before changing code. (4) Fix only demonstrated failures with regression tests; preserve all earlier qualified results. (5) After the actual disk gate passes, qualify installed authenticated desktop login, reboot/UEFI and interrupted-install recovery, then remaining manual-upgrade/license/latest-source/performance gates listed in docs/build020-acceptance-current.md. Physical firmware/Recovery Utility/UFS/peripheral gates and binary withholding remain unchanged. No Build 021.

On completion, preserve run artifact with ignored helper: Python .jr-tools/import_runtime.py 150796773549 calamares-full-disk. It verifies archive SHA, imports original reports and selected PNGs only. Do not rerun qualified tests unless affected by demonstrated changes. If usage is exhausted, retain this checkpoint and let the remote job finish; do not cancel it or fabricate a result.

## Current checkpoint — verify CI before building

Last published implementation/workflow checkpoint before this update: `7976bcd`; confirm Git HEAD/remote. Use `git log/status` and existing CI results; do not blindly replay old pending notes. RC1 incomplete; $0 spent.

Passed and preserved: mandatory review fixes; prior generic-Debian GNOME/Lite authenticated switching/locking/setup; full App Center and Firefox/Chromium native transactions; Firefox authenticated reboot on both architectures (48906637857); Chromium authenticated reboot on both (48977079574). Current candidate-kernel security, visible Lite and actual 2,485,125,120-byte GUI image-file cancellation/retry/copy/hash/installed boot/reboot/fsck passed at 6217e5b (48903291452). This copier creates a regular file, not a disk installation.

Active investigations:
- Actual full retry 7976bcd/49023135966 passed native weak rejection/strong acceptance and exact target summary. It FAILED before install because fixture expected Install now instead of the actual Install Now button (PNG160). Exact label corrected; regression rejects wrong casing/disabled buttons, local two tests pass. Product/image unchanged; next actual disk retry pending. Genuine validated-password PNG120 and confirmation PNG160 preserved in screenshots-only ZIP. Do not repeat passed image/kernel gates.
- Actual disk install 4d577da/49019269529 FAILED at native Users Next: missing CrackLib dictionary, confirmed serial and screenshot. Source ISO hash matched; no install/installed boot pass. Narrow dependency repair adds signed cracklib-runtime+wamerican, native generation and real weak/strong checker probes; local guard/fixture tests pass. Both component architectures passed 49021534726. Updated ISO native dictionary probes, exact repeat/four-way boots/isolation/shutdown PASSED 49021551215; new withheld hash e8b2c7ad75ad1b6aa269e4f933984e029b4df149cca4a9d68ac7c81d8dc5e1c7. Full-install test now repinned to that qualified input; actual installation/installed boot is next. Preserve previous image/kernel/preflight passes. No password-check bypass/deadline increase.
- Native Calamares: actual native wrong/correct authentication, accessibility and cancellation passed 7c2f33f/48984379059 after adding signed Debian dbus-x11. Adopt only that dependency in the opt-in live profile; missing-helper guard added. X11 advertisement was already present; no product hook/policy changes. Frontend 6d886de test failed because Return left focused ttk Try unactivated; fixture now uses normal Space without deadline/assertion changes. New opt-in 16 GiB virtual preflight requires full unchanged target SHA and cancels before any install; actual test pending. Full disk installation remains open.
- ISO: ad60454/48984973476 passed actual OS byte-identical repeat and all four BIOS/UEFI CD/virtual-USB boots with active graphical.target, unchanged sentinel/ISO and natural shutdown. Hash 2e6d642de680ce8853ecf288dcaf4c764885a9d84fbe645a7e768e604f46cf11, binaries withheld. Build-time process-local clock/all-file dates only, no host/runtime change. Profile excludes Calamares; disk installation, full desktop login and Secure Boot remain open. Preserve earlier failed trials; static cycle theory was falsified.
- Rootfs reproducibility: 5ff1616 repeat 48977054389 failed with only C-local-metainfo.xb differing. A new pair at be960f1 (48979319724) passed byte-identically with native Lite boot. Earlier divergence remains unexplained; failure-only audit did not run on the matching pair. No cache deletion/normalization adopted. Old reproducibility passes remain scoped evidence.
- Clean Obiwan composition: 9c80379/48985559929 PASSED real same-build Lite/GNOME security/shutdown/fsck, native GNOME startup, clean FIT/GPT/DT/tested-kernel identity and byte-identical IMG/BIN packaging. Genuine GNOME frame 045 visibly renders at 1920x1080. Preserve earlier black frames and failed packaging, but do not rebuild these passed gates unnecessarily. This freezes 6217e5b product; latest-source integration remains separate. Physical firmware/Recovery Utility/UFS/peripherals and binary publication remain gated.
- Native preflight: 6686291/49014383842 PASSED real Try/Install route, native wrong/correct authentication, three-page/capacity/partition navigation, serial roles, cancellation, graceful chooser/process exit, natural shutdown/fsck and unchanged full 16 GiB target SHA. Preserve earlier cancelled inversion evidence, but do not rebuild the passed preflight. Separate new install-disk020.yml now attempts actual installation and installed BIOS/GDM boot; generated fixture regression/syntax only passed so far, actual runtime pending. No human desktop/EFI/retry or physical claim.
- Calamares-enabled ISO 4a05afd/48986955603 failed repeat because SquashFS payload differs (other three components matched). 1c312ce/49009813803 identified exactly ldconfig aux-cache and regenerated D-Bus machine-id. Narrow repair keeps builder cache, omits only auxiliary cache from SquashFS and restores validated empty system ID + D-Bus link for normal boot generation. Runtime linker/AppStream/policies unchanged. Three POSIX identity regressions passed both Linux architectures (49011228702); Windows skipped. Calamares-enabled actual ISO repeat/four-way boot and initialized identity passed 0c9145f/49011406402; image hash fc7357ec8b6d86667a1ad3937792f4eac060849f30c8db9b41320c59d4ba2005, withheld. Full installer remains open. Do not rebuild passed ARM kernel gates.


Remaining gates include genuine disposable-disk installation/firmware boot/cancellation/recovery, manual package upgrade path, final image reproducibility/source-license inventories, x86 Secure Boot chain, candidate graphical readiness and physical/firmware/Recovery Utility requirements. See docs/build020-acceptance-current.md and docs/build020-installation-and-recovery.md. Preserve actual screenshots and SHA provenance. Never release installer-source.img: it contains private disposable test credentials/autologin/timers.

## Continuity archive

All previous AGENTS notes are preserved byte-for-byte in `docs/continuity/AGENTS-build020-through-0c83f48.md` (SHA-256: 49837b426fa86c50c7a2e48360aa2e10807e2b68186bc3a7a07983d91639fc61). They are historical evidence, not current pending instructions. Read only relevant entries. Full original test artifacts remain under hardware/build020-evidence/.

## Deferred Build 021 — JR IconKit (owner requirements)

Do not implement Build 021 until Build 020 RC1 software qualification passes. Saving this specification does not qualify RC1, authorize physical Chromebook changes, or release boot binaries. Continue existing Build 020 qualification first; preserve all verified features, evidence and security protections.

Implement a complete customizable iOS/macOS-inspired icon system shared by JR LiTE Mode and JR Desktop Mode:

- JR Glass: rounded-square icons with glass highlights and gradients.
- JR Mac: macOS-inspired application, folder, storage and system icons.
- JR Classic: standard Linux icons.
- Automatic: adapt to current light/dark appearance.

Research compatible open-source packs including WhiteSur, MacTahoe and other available macOS/iOS-inspired themes. Reuse assets where appropriate to conserve time and usage. Verify redistribution licenses for the actual selected assets and preserve licenses/attribution. Do not redistribute unauthorized proprietary Apple assets. Theme names or repository licensing alone do not establish provenance for every bundled asset.

Add Settings → Personalization → Icons: theme selection, genuine live icon previews, light/dark/automatic appearance, accent-colored icons, adjustable size, restore defaults, preferences persisted across reboot. Apply changes immediately without reboot.

Integrate with both JR desktops, GNOME, launcher, taskbar/dock, file manager, App Center, Settings, desktop shortcuts, installed Linux applications and Android applications when Android is enabled. Create original JR-branded system-application icons; provide appropriate unsupported-application fallbacks. Android remains disabled at startup and existing runtime protections remain intact.

LiTE uses lightweight static SVG/PNG assets with minimal CPU/GPU/RAM overhead. Normal Desktop may offer richer glass visuals while preserving responsiveness. Support ARM64 and AMD64, with all icons available offline. Test actual theme switching, persistence, compatibility, accessibility, rendering and measured performance on both architectures; do not infer results from previews or asset generation alone.

Work autonomously through implementation/testing/repairs after the RC1 gate passes. Avoid unnecessary builds, repeated analysis and file reads. Budget $0; no purchases or additional credits. This queued feature must not interrupt Build 020 RC1 qualification.

## Additional deferred Build 021 owner requirements

After RC1 software acceptance passes, owner authorizes Build 021 JR IconKit (existing specification) and JR Wallpaper Engine. Research .tendies package format/provenance and safe importing; support compatible animations, layers/depth effects, static fallback and battery saving. Handle absent Apple MercuryPoster assets gracefully; do not bundle proprietary Apple assets. Native GNOME and Personalization integration required. Treat imported packages as untrusted data: no arbitrary code execution or extraction outside the destination. No implementation before RC1 gates pass. Maintain $0 and hardware/security restrictions.
