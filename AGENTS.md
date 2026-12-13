# JR OS Lite development

## BARLA diagnostic download repaired — original failure preserved

4afda8a component49163664556 PASSED both architectures. Diagnostic49163830373/job151238654445 FAILED before any image construction/VM tests: gh release download tag lookup returned release not found for private draft. No build/boot pass inferred. Provider log and SHA provenance retained hardware/build020-evidence/4afda8a-49163830373/barla-boot-diagnostics/ (no artifact existed). Confirmed with authorized owner read: draft480712057 is readable, retained original ISO asset876031796 has SHA9898bab7, but /releases/tags/build-020-developer-preview-1 returns404 even to owner. This is draft/tag routing, not evidence of missing bytes or need to rebuild the original OS.

Workflow now reads exact release ID, requires private draft + unique uploaded ISO + expected API digest, streams asset ID with application/octet-stream then verifies whole-file SHA before constructing diagnostics. New focused regression added;4 diagnostic tests pass. Reuse prior kernel/source/EFI/ARM/preview audits; no public publication, no physical/security changes. Recovery49150750505 successful reports also imported/preserved. Next dispatch corrected diagnostic job once after verified push/component gate; no duplicate active diagnostic run. Must obtain actual diagnostic VM passes/private asset and physical stage logs before claiming/fixing root cause. Owner local download hash and latest DD-mode result still pending. Android off, Build021 deferred, $0.

## URGENT physical BARLA boot failure — publication held

Owner reports original9898bab7 preview GRUB/kernel6.12.121 start, USB/Realtek Bluetooth/internal29.1GiB eMMC detected, normal black/blinking screen around62–66s, Ctrl+Alt+F2 unavailable. PDLOG disconnects are last visible messages, NOT a proven cause. Local downloaded ISO hash remains unverified. Initial Rufus ISO mode failed; latest DD-mode result pending (do NOT claim DD also failed). nomodeset/removing serial did not resolve. Old virtual-diagnostics entry eventually powered off; source proves it intentionally powers off after checks, so that alone is neither a crash nor hardware pass. Facts preserved in hardware/build020-barla-physical-report.json.

Recovery49150750505 completed SUCCESS, original ISO/source assets retained on private draft480712057. PUBLICATION NOW ON HOLD due physical failure; owner-authorized draft note updated to warn, assets preserved. Never follow older automatic/public publication instructions until this blocker is resolved/reviewed. No physical disk, firmware or security changes performed. Preserve all earlier successful EFI/ARM/preview audits by exact scope.

Inspected exact source packages using hashes from prior audit: live-boot1:20250815~deb13u1 and initramfs-tools0.148.4. Live discovery has60 one-second retries, making it a hypothesis, not a diagnosis. Original kernel/config/security/Android remain unchanged. New barla-diagnostics020 workflow reuses retained private ISO (no rootfs/compiler rebuild), verifies original hash, inspects initramfs modules, adds six read-only boot-stage hooks plus independent bounded early-systemd observer with RAM-only logs and native startup/unit/mount/driver/framebuffer errors. Preserves original initramfs driver/firmware inventory and PAM/root lock/GDM/live-storage guard hashes.

Physical text diagnostic entry stays on, uses ordinary multi-user target/native login protections, omits only the graphical splash for visibility; separate graphical trace preserves GDM/Wayland with no forced X11. No open root shell, driver blacklisting, access-control changes, fsck bypass, physical writes or Android startup. Native original-startup control retained; VM-only entry clearly labels automatic poweroff. Snapshots span120s to cover reported66s boundary. Original mounts limited to known live label, nopersistence/noswap preserved; diagnostic entries also suppress GPT automatic discovery. These are observation variants, NOT boot fixes.

Three focused component tests and generated hook/observer/workflow shell syntax pass locally; marker-placeholder defect found by test and fixed. Runtime image not yet compiled/boot-qualified. Next require component CI, dispatch barla-diagnostics020 ONCE; must pass actual BIOS/UEFI CD/USB + stage/isolation checks and separate text UEFI USB stays-on/root-overlay/no-swap/sentinel/normal-ACPI-shutdown test before private diagnostic staging. Fresh GRUB mastering avoids importing stale GPT/ElTorito ranges; Secure Boot remains unqualified. Do not rerun unrelated EFI/ARM/kernel or preview source qualification. Then obtain physical stage results before changing drivers/filesystem/startup behavior. No root cause/physical success claim, no public RC1, Android off, Build021 deferred, $0.

## Active preview recovery49150750505 — wait without duplicate qualification

Published implementation4da07d6f35d97e2f4f3de19cecd4128c2eaf2710; both architecture component49150571660 PASSED and5 targeted local tests/5 shell syntax steps passed. Owner credentials created exact historical frozen tag and private draft480712057 successfully, no secrets copied to CI or security settings changed. Dispatched recovery developer-preview020 once:49150750505 IN PROGRESS on exact4da07d6. No other active preview dispatch and no VM/kernel/installer qualification repeats.

The job FIRST tests ordinary Actions asset upload to the owner-created draft before expensive reconstruction. Then reconstruct ISO9898bab7 and necessary source assets, reuse original hash-pinned safety/license audit, compare all package/copyright/source-file identities, upload only absent assets, validate remote SHA256/size/state, refuse overwrite/publication. Original large binaries/source bundles were ephemeral and cannot be recovered from reports; reconstruction is necessary. Original successful audit980 packages/642 sources remains preserved, no invented requalification claim. Archive packaging digests can differ; new SHA256SUMS must describe actual new archives and exact same ISO bytes.

On completed job: import developer-preview-audit reports first; inspect upload preflight and complete draft manifest. If successful verify all expected release assets, complete source coverage, source/safety reports, notes and uploaded ISO SHA9898bab7 against SHA256SUMS, no partial assets, draft480712057/prerelease/tag/frozen-ref match. Owner has ALREADY AUTHORIZED public experimental live-only publication: after review use authorized owner credentials PATCH /repos/richardsonju2011-wq/JR-OS-LiTE/releases/480712057 with draft=false,prerelease=true,make_latest=false, not another create/force/overwrite. Then verify anonymous access and remote asset digest; provide real ISO URL https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/download/build-020-developer-preview-1/JR-OS-LiTE-x86_64-Developer-Preview.iso and SHA256SUMS link ONLY after public availability. Do not ask redundant publication permission. If preflight still403, record exact error and pursue authorized credential path without security weakening or repeated reconstruction.

No public ISO yet, no RC1/physical BARLA qualification claim, no Chromebook/USB writes/settings changes. After preview publication resume genuine GPT80/ElTorito reconstruction and new-greeter AT-SPI registry lifecycle fixes. Stop while waiting for CI; Android off, Build021 deferred, $0.

## Preview publishing403 recovered with authorized owner credentials

49143911939/job151175013183 FAILED ONLY draft creation HTTP403 Resource not accessible by integration; Actions token already had Contents:write. Exact ISO reconstruction, locked-account/live-storage safety,980 package copyrights,2054 corresponding source files covering642 source packages (including embedded sources), packaging and checksums PASSED. Original5-file artifact archive SHA b6147d3cf04e1ec73fafa7a7b3aedca6939bfd0f161a3f367596f405f09f6ada imported under hardware/build020-evidence/0bacf83-49143911939/developer-preview-audit/. Audit SHA5f1a0eaf7818eb2ae45781125c494158f387f2bb90f02e59a9dbaf086730e592; safety SHAc81c012b56aa01a1b4bd5ead75bd0087a128cfa4e3e16474fbe31e22c65157f4; ISO9898bab7 exact.

Authorized owner repository credentials verified admin/push and successfully created frozen tag build-020-developer-preview-1 at176372a6771300a7cc103e2461b891fa7dc0bd20 and private draft release480712057. No owner credential copied to CI, no security/settings changes, no old assets/history overwritten. The restricted Actions integration no longer needs to create the historical tag/draft. New workflow first tests uploading a harmless staging receipt to this exact owner-created draft; fail before construction if permission still denied.

No binary/source bundles were retained by ephemeral failed job; reports alone cannot recover their bytes. Reconstruct same exact ISO and corresponding source assets only. Reuse hash-pinned successful safety/license qualification; verify reconstructed package/copyright identities, complete source coverage and every downloaded source file against original2054 hashes. New archive packaging digests may differ and must be recorded truthfully. No repeat VM/kernel/installer qualification. Upload helper accepts only draft480712057/prerelease/tag/frozen-ref, validates every remote asset SHA256/size/state, skips identical assets and refuses any overwrite/publication. Five targeted regressions passed locally;5 generated shell steps parsed. Runtime upload permission/reconstruction still require CI.

Next: publish source/checkpoint normally, wait for component gate, dispatch developer-preview020 once after checking no active duplicate. On success review complete draft asset manifest/SHA256SUMS against new recovery evidence and original audit, then use authorized owner credentials to publish draft as experimental prerelease and verify anonymous ISO link/hash. Do not present a private draft URL as a download. Continue Secure Boot/GDM fixes afterward; no physical changes/Build021, Android off, RC1 incomplete, $0.

## Active Developer Preview audit — stop while waiting

Published implementation0bacf839d17c988b06b8a808535f9f1b203a5678; dual-architecture component49143775100 PASSED, all4 generated workflow shell steps parsed,3 local preview guard tests PASSED. Registered push skipped expensive staging as intended. Dispatched developer-preview020.yml exactly once after verified remote SHA and component success:49143911939 IN PROGRESS on exact0bacf83. No duplicate/rootfs/kernel qualification dispatch. Build reconstructs frozen176372a/known9898bab7 bytes; audit stages corresponding sources/copyrights and can create DRAFT ONLY tag build-020-developer-preview-1. No public download URL exists yet.

Next: inspect completed49143911939 job/report before any retry. Import reports-only artifact (add developer-preview-audit helper allowlist). If safety/source/hash fails, preserve originals and fix exact error. If successful, review preview-safety/source-license audit, all assets/SHA256SUMS including ISO9898bab7 and full corresponding-source bundles, original VM evidence, notes and draft=true/prerelease=true. Check no partial upload; do not overwrite existing assets/tag. Owner authorizes public experimental live-only preview after applicable preview gates; publish the complete draft normally when review passes, verify anonymous download availability and asset SHA256, then provide actual direct ISO/checksum URLs. This is not RC1/Stable/BARLA or Obiwan physical qualification. No firmware/security changes or physical writes authorized. Exact preview use/limits in docs/build020-developer-preview.md.

After preview, resolve persistent Secure Boot GPT80 overlap by fresh validated GPT/ElTorito construction (replay-last alone failed), and actual new-greeter AT-SPI registry activation/GLib stall without disabling accessibility/forcing X11/auth weakening. Wayland49140817607 is now COMPLETED FAILURE both architectures; imported ARM64/job151165096219 original reports too. No old Wayland jobs remain active. Existing EFI and ARM passes remain preserved, no repeats. Stop now because preview audit is the pending prerequisite; avoid polling. Android off, $0, RC1 incomplete, Build021 deferred.

## Developer Preview authorized separately — preparation checkpoint

Owner now prioritizes an experimental x86 live-only Developer Preview for existing AMD BARLA/MrChromebox UEFI, separately from RC1. Reuse exact frozen176372a/ISO9898bab7 and preserve BIOS/UEFI live + native EFI successes. This does NOT authorize firmware/security changes, USB/internal writes, BARLA compatibility claims, full RC1 designation or ARM binary release. No preview is public yet.

New developer-preview020 workflow reconstructs exact known hash, checks locked root/no human or QA accounts/no autologin/live automount+maintenance guards/Android-off startup, and collects every installed package copyright plus signed-index corresponding Debian source archives including Built-Using/Static-Built-Using. Includes frozen JR source, audit tooling, original VM evidence and SHA256SUMS. On successful audit only, stage owner-only draft prerelease build-020-developer-preview-1, refusing overwrite; review actual reports/assets before public publication. No binary Actions artifacts (reports only), public GitHub Releases used for eventual distribution. Three focused fail-closed audit tests PASSED locally; workflow/audit runtime untested. No additional BIOS/EFI/kernel/rootfs qualification repeat is authorized merely for renaming exact bytes; failed hash/source/safety audits block staging/publication.

Latest failures: SecureBoot49140825750/job151165112729 FAILED same GPT1/2 overlap80blocks even with replay last; original evidence imported. Correct replay order alone is insufficient. Next inspect imported GPT/HFS/ElTorito structures and reconstruct fresh metadata instead of preserving stale ranges; retain signature/negative/kernel safeguards. Wayland49140817607 AMD64/job151165096582 FAILED after native login/preferences/lock passes. New stderr confirms new greeter org.a11y bus returns address but AT-SPI RegisterClient times out/GLib aborts; actual GDM screen is present. Original diagnostics imported. ARM64/job151165096219 still active at first check; do not duplicate/cancel the run; import after completion. Production root cause still unresolved, no accessibility disabling/X11 force/PAM or assertion changes.

Priorities: first audit/stage/review and publish preview only if its live-only gates pass; provide real ISO URL/checksum only after public asset verification. Then fix actual Secure Boot composition and greeter registry lifecycle, not more blind retries. Keep official RC1 withheld until its stronger gates pass, preserve EFI49121762276/ARM49121243528+49121680811 passes. Stop when only CI waiting remains; no Build021, Android off, $0.

## Active focused qualification — 91acc86 continuation

Both architecture component runs49140502203 (eac4885) and49140590154 (91acc86) PASSED. Verified remote HEAD91acc869b46605beca617a43b712a171bcb3b9ac and no existing active/duplicate workflow_dispatch runs before dispatching exactly once:

- Wayland49140817607 IN PROGRESS on exact91acc86, ARM64+AMD64. Existing failed GDM-after-logout screenshots show native username screen; registry activation stalls, widget stderr was discarded. This run captures bounded real widget stderr/new-greeter context/registry logs with unchanged native PAM/lock/accessibility/session-type/four-switch/shutdown/fsck assertions. Diagnostic instrumentation is not a claimed lifecycle fix. Import both completed jobs as wayland-arm64/wayland-amd64; identify actual registry/D-Bus error before production edits.
- Secure Boot49140825750 IN PROGRESS on exact91acc86. Tests corrected replay-after-file-mappings order against prior GPT80-block overlap, then actual factory-enrolled virtual SecureBoot/lockdown/signed CD+USB boot and unsigned-kernel rejection. Import completed job as secureboot-live. No signing check, GPT guard or auth relaxation; no installer-chain/release pass inferred.

No EFI/ARM/rootfs/kernel repeat. Preserve EFI49121762276 and ARM49121243528/49121680811 successful original evidence. Runtime changes/new image identity still require applicable current-source checks. Stop now because CI results are the only remaining actionable input; do not continuously poll. Owner has AMD BARLA Chromebook with existing MrChromebox UEFI for eventual physical live testing; availability is NOT authorization for firmware/security changes or physical disk writes, and no BARLA compatibility pass exists. Separate x86 release authorized only after all applicable x86 acceptance gates; unrelated Obiwan hardware gates need not delay it. No ISO published, no Build021, Android off, $0.

## Stop-point: waiting only for component CI

Published and remotely verified eac4885813437c000108b4a0b297a207c582f88d. Automatic dual-architecture component run49140502203 IN PROGRESS at the single post-push check. No targeted runtime reruns dispatched yet; no old five qualification jobs remain active. Seven focused local fixture tests passed. Preserve all imported EFI/ARM successes and both original failures.

After component49140502203 passes, dispatch secureboot-live020.yml and wayland020.yml once each on the verified repair-branch HEAD (subsequent checkpoint-only docs changes do not change tested code). Check for existing workflow_dispatch runs first and record exact SHA/run IDs. No EFI install, ARM rootfs or kernel repeat. Secure Boot order fix still needs actual GPT/boot proof; Wayland change only adds missing diagnostics, so inspect native registry/compositor stderr/context before choosing a real lifecycle repair. Do not call Wayland resolved or publish an ISO. Owner specifically allows stopping when only CI waiting remains; stop now, $0, Android off, RC1 incomplete, Build021 deferred.

## EFI and ARM passes preserved; two failures isolated

Latest five checked runs all COMPLETED; no old jobs remain active. EFI49121762276/job151104471639 on a84743f PASSED actual native EFI installation, matching vendor/fallback loader checks, two installed wrong/correct-password JR Lite boots with distinct boot IDs/persisted identity/home/preferences, natural shutdown and final read-only ext4/FAT32 fsck. Exact frozen176372a/ISO9898bab7 only, not new installed/default Wayland or Secure Boot. Original result JSON/PNGs/logs/checksums imported. Do not repeat this pass unless affected.

ARM reproducibility/desktop49121243528/job151102819628 (f8e7c91) and49121680811/job151104202104 (a84743f) PASSED; originals imported. Latest rootfs SHA256 fd85d66abf1d5fae8f33e57d74dc7530c45e9d45747e578785a9aabb0da0ce1a. These are packaged-kernel QEMU Lite/repeated-rootfs passes, not new board IMG, Wayland switching, Android ARM or physical evidence.

SecureBoot49121767336/job151104487837 FAILED before boot: GPT partitions1/2 overlap80 blocks when replay preceded replacing EFI/FAT data. xorriso documents replay AFTER file mappings. Move replay after all maps for positive/negative prototype; add order regression. No partition validation/signature check removed. Runtime remains unqualified.

Wayland49121473796 FAILED ARM64/job151103543638 and AMD64/job151103543910 after native login, product own-user preferences and native negative/positive lock tests passed. After first logout, actual screenshot shows native GDM username screen; accessibility registry activation times out and observer children trap in GLib. Existing widget helper discarded stderr, so 'native GDM after logout' timeout alone did not prove GDM absent. Preserve all originals; add bounded/deduplicated failed-widget stderr, actual new-greeter context and registry/compositor journal diagnostics before any production lifecycle repair. This is diagnostic instrumentation, NOT a claimed root-cause fix. No deadline increase/auth bypass/root session setters or assertion weakening.

Four Secure Boot fixture tests and three Wayland fixture tests PASSED locally. Next publish, require Linux component gate, dispatch at most one secureboot-live020 and one wayland020; no EFI/ARM repeat. Stop when CI waiting is the only work. Owner authorizes separate x86 ISO release after ALL applicable x86 gates pass, without waiting for unrelated ARM physical gates; this does not waive installed/default Wayland, signed live/installed chain, recovery/update/source/license/performance or final identity requirements. No ISO release yet; no Build021, $0, Android off, Chromebook physical protections unchanged.

## Maximum-efficiency checkpoint — active jobs left running

Owner: allowance critically limited (16% five-hour,25% weekly at instruction). Check existing CI once; do not wait/poll continuously, duplicate jobs, repeat unaffected passes, buy credits or begin Build021. Stop after publishing this checkpoint rather than spending usage waiting. Conserve reasoning/file reads; use targeted scripts and free GitHub Actions for lengthy qualification. Budget$0.

Latest published implementation a84743f82680fcf2e813a1fee5ddda9123f26415, native session implementation f8e7c91d9d2b71ee0657079a0d26f58461ac94c7. Both architecture component49121680873 PASSED before these dispatches. Most recent single CI check: all five runs below IN PROGRESS; none cancelled or duplicated:

- EFI native install49121762276 on a84743f, firmware=uefi; exact frozen176372a/ISO9898bab7. Must inspect actual Finish, two installed authenticated boots and final FAT/ext4 fsck. It does not qualify new Wayland payload.
- Signed live component49121767336 on a84743f; pinned Debian shim/gcd/MokManager and official unsigned negative kernel. Require actual SecureBoot1/SetupMode0/lockdown and native rejection. No installer/physical/release pass inferred.
- Product Wayland + four authenticated GNOME/Lite transitions49121473796 on f8e7c91, both architectures. Preserve earlier native auth/lock passes; require new session identities, actual Wayland/X11 types, shared home/preferences and inactive desktop cleanup.
- Automatic ARM reproducibility/desktop49121243528 on f8e7c91 and49121680811 on a84743f. Leave both existing runs active; do not dispatch another rootfs/kernel/image job.

### Next small tasks suitable for independent continuation

1. Read completed job IDs/results, then import original reports with .jr-tools/import_runtime.py JOB calamares-full-disk / secureboot-live / wayland-arm64 / wayland-amd64 / actual-arm64-boot-frames as appropriate. Never infer success from a run PID/hash or partial stage. Preserve failures before edits.
2. If EFI read-only observer still fails, inspect its exact timeout versus actual native transaction progress; preserve40-second probe/900-second completion limits, confirmation and Finish/boot/fsck assertions. Do not retry blindly or treat a living process as completion.
3. If product Wayland fails, inspect native own-user AccountsService readback, actual GDM session type and ordinary logout cleanup. Do not force sessions as root or weaken PAM/Polkit/lock tests.
4. If Secure Boot staging fails, inspect exact authenticated package paths/licenses/hashes first. Runtime requires actual firmware variables, lockdown and negative signature rejection; never disable validation or enroll keys to pass.
5. After targeted session success, qualify installed/default/new-account routing, guest-initiated reboot, native interrupted install/recovery/retry, actual manual upgrades/protected packages, final performance/stability, source/licenses and new exact source/image identity. New runtime cannot inherit prior source image passes.
6. Primary Obiwan: board-specific external native installer still missing; current-source final ARM composition pending product gate. Preserve kernel/config/DT/standard keyboard/audio and UFS112b0000.ufshci isolation. Existing Android x86 evidence unchanged/off at startup; ARM Android/crosvm/KVM/SurfaceFlinger/Mali unresolved. No Android/kernel/overlay source changes authorized.
7. Current firmware external-boot/key policy after reset, actual Recovery Utility write/readback, physical UFS/peripherals/power/thermal/recovery require owner hardware evidence/explicit write authorization. Boot-screen state question remains unanswered; no crossystem/flashrom or settings changes. Binaries withheld, RC1 incomplete, no Stable/physical claims.

Current acceptance index corrected/consolidated at docs/build020-acceptance-current.md; prior bytes archived docs/continuity/acceptance-through-a84743f.md SHA256 fa4f1ea6d157397d0fa8dbd8e180ddb50de8629168001f64d9ebc18112b871ed. Earlier screenshots/logs/hashes remain intact. Normal non-force publication only; preserve original build-020 at ecb42614d77c6b06c545d0e52e67036dfcabfb5b.

## EFI observer and Secure Boot package failure preserved; targeted repairs

ed5040a/EFI49118594819/job151094500970 FAILED before installation completion: bounded read-only --installer AT-SPI probe exceeded40 seconds while native UI screenshots progressed from partition flags1% to mounting3%. Exact original reports/PNGs preserved under hardware/build020-evidence/ed5040a-49118594819/. No native install/boot/fsck pass inferred. Prune unshown Qt installer wizard descendants and retry only read-only TimeoutExpired while native installer still exists, within unchanged900-second overall completion deadline. Real native failure/installer exit still fails; final Finish, authentication and fsck assertions unchanged. Five full-fixture and two GUI-fixture regressions passed locally. Installer workflow freezes qualified product176372a/ISO9898bab7 while current fixture tests the repair; it does not qualify the newer Wayland payload.

SecureBoot99ad73a/49120796395/job151101415414 FAILED before boot: download-only request omitted dependency shim-helpers-amd64-signed providing pinned mmx64.efi.signed. Add explicit signed helper and common license package downloads; retain asset hashes and signature/lockdown assertions. Original host reports preserved; no Secure Boot pass inferred. Three focused component tests and two unaffected Firefox observer tests passed locally. Product f8e7c91 component49121243515 PASSED both Linux architectures; automatic ARM desktop49121243528 and freshly dispatched dual-architecture product Wayland/switch test remain active. Do not duplicate; locate run by exact f8e7c91 SHA. Android off, $0, RC1 incomplete, binary release blocked.

## Product Wayland routing and repeated-switch qualification prepared

Register genuine jr-wayland.desktop from the existing GNOME launcher; jr-os-lite remains alphabetically first for a new account. JR selector/setup now use the signed-in user native AccountsService setters with exact property readback before local preference commit; errors retain the current session, root cannot choose another account. A GNOME choice in the X11 first-login chooser returns to GDM for a real Wayland login instead of trying to convert an X11 child into Wayland. Explicit existing X11 GNOME fixture entry remains usable. No PAM/Polkit/autologin/locking changes.

Targeted Wayland fixture now requires byte-identical product entry (no replacement), tests the actual product preference function, then four real GNOME-Wayland/Lite-X11 transitions through normal password GDM login. Require different session IDs, same boot/shared user-owned sentinel, persisted selection and inactive compositor/service cleanup. Local mode/backend/fixture/manifest/external-root tests passed (GUI/POSIX-only cases explicitly skipped on Windows); Linux CI and real runtime tests required before claiming this feature works.

This changes deployed runtime/rootfs: earlier ARM image570faf50 and x86 ISO9898bab7 passes are preserved for their exact prior source, NOT inherited by this new payload. Do not rebuild image/kernel before targeted session gate passes. Existing EFI49118594819 and SecureBoot49120796395 stay active on their frozen checked-out source; no duplicates. Secure Boot component99ad73a dispatched after component49120658854 PASSED; reports only. Primary board installer/firmware/writer/physical/Android ARM gates remain open. Android off, $0, RC1 incomplete, binaries withheld.

## Secure Boot dispatch registration checkpoint

f6eb060 published and both architecture component49120486768 PASSED. Initial new secureboot-live020 dispatch returned HTTP404 because workflow had not been registered on this non-default branch; no job started. Add push-path registration with job guarded workflow_dispatch (push skips expensive qualification), then normal push, verify exact source/regression and dispatch once. EFI49118594819/job151094500970 still active, do not duplicate. Product default Wayland/board installer/physical gates remain open. $0, Android off, binaries withheld.

## Wayland owned-preference and AMD visual PASS; Secure Boot component prepared

ed5040a/run49118608273 PASSED ARM64/job151094544570 and AMD64/job151094544870. Native wrong/correct GDM login, actual Wayland session/socket/Settings, ordinary-user native AccountsService SetXSession/SetSession/SetSessionType with readback, inactive Openbox absence, native lock negative/positive authentication and natural shutdown/fsck passed. AMD single virtio-vga adapter fixes the blank dual-GPU recording; genuine 1920x1080 Settings/lock PNG ZIP docs/screenshots/build020-wayland-amd64-settings-lock.zip preserves originals/hashes. Product default routing/persistence and candidate-kernel Wayland are separate, still open.

Separate Secure Boot component prototype uses the unchanged qualified9898bab7 ISO from frozen176372a source, authenticated pinned signed Debian shim/gcd/MokManager, factory-enrolled private OVMF variables, actual SecureBoot/SetupMode/lockdown assertions and official unsigned Debian kernel rejection. No product/kernel/firmware change or keys enrolled. Three local input/boundary tests plus three Wayland tests passed; runtime workflow not yet dispatched/passed. Reports only; no signed installed chain, production, physical or release qualification inferred. EFI49118594819 remains active; do not duplicate. Android off, $0, RC1 incomplete, binaries withheld.

## Active final-checker EFI / owned-preference Wayland gates

**49118594819** EFI retry and **49118608273** ARM64/AMD64 Wayland display/normal-user preference test active on exact **ed5040aa6f30abf8475827f7e9fd0205ba2482bf**, after both architecture regression49118259315 PASSED. Do not duplicate. EFI source9898bab7 unchanged; host dosfstools/absolute fsck/fail-fast guard fixed, previous run already passed install/two authenticated boots but final fsck unqualified. Wayland prior native login/lock functional passes49115339173 preserved; new test fixes duplicate AMD virtual GPU and tests real ordinary-user AccountsService authorization before production routing. Product Wayland registration/persistence and AMD visual proof still pending. Native ARM Settings/lock PNG ZIP published. Firmware read-only state question sent to owner; no answer/permission assumed. $0, Android off, RC1 incomplete, binaries withheld.


## Native Wayland functional PASS; visual/default integration remains open

3510e2c/run49115339173 PASSED AMD64/job151084233815 and ARM64/job151084234114 actual native GDM negative/positive password login, logind user Type=wayland/current-PID GNOME startup, real Wayland socket/Settings accessible frame, native lock wrong-password rejection/correct unlock, natural shutdown/fsck. Observer Type=simple resolved startup blocking. Original reports/PNGs preserved; genuine ARM Settings/lock1920x1080 ZIP docs/screenshots/build020-wayland-arm64-settings-lock.zip includes hashes. No production default registration, candidate-kernel Wayland or physical hardware pass inferred.

AMD captures lack visible GNOME UI despite native functional checks; kernel reports default bochs VGA primary in addition to explicit VirtIO. Next fixture uses one AMD virtio-vga adapter with default VGA disabled, leaves ARM GPU unchanged, and adds actual ordinary-user AccountsService preference changes through native user scope before product routing changes. No root setters/permissive policy; inactive Openbox must stay stopped. Three targeted local regressions passed. Existing authenticated ARM/AMD Wayland results preserved; AMD visual and normal-user preference authorization remain unqualified until new results. EFI host-checker dependency fixed separately; image9898bab7 unchanged, no kernel/image replay. $0, Android off, RC1 incomplete.


## EFI native installation/boots passed; final host checker missing

977be3f/run49113128765/job151077270586 overall FAILED after actual native EFI installation, identical vendor/fallback PE validation, two installed UEFI boots, native PAM wrong/correct login/JR Lite desktop and cold-restart identity/preferences/user-file checks PASSED. Original reports/PNGs/host job log preserved. Last traceback is host FileNotFoundError fsck.fat, not an OS boot or authentication failure. Actual ESP/root final filesystem validation remains unqualified; do not label the overall job passed.

Fixture host lacked dosfstools although product/guest already contains it. Add host dependency, absolute /usr/sbin/fsck.fat and fail-fast executable check before fixture construction; four local fixture regressions passed. Source ISO9898bab7/kernel unchanged, no image/kernel replay. Original private target/check images were not retained/uploaded, so complete fresh native installation is necessary to obtain real final filesystem evidence; hashes cannot substitute. Wayland49115339173 remains active independently. No security/confirmation changes, Android off, $0, RC1 incomplete.


## Current active runtime qualification

Wayland retry **49115339173** on exact **3510e2cff4f7ef6bdab80958fc7fe48c0f080054**, after both architecture regression49114970174 PASSED. Type=simple observer/serial error capture repaired; native PAM, actual Wayland/Settings/lock/fsck assertions unchanged, product default registration still unqualified. Prior49113144924 failed both architectures and is preserved. EFI **49113128765** remains active on977be3f using qualified9898bab7 source. No duplicates/image/kernel replay. Secure Boot asset inventory49113520595 preserved; only signatures/metadata, not verified boot chain. On completion import original job artifacts first, diagnose actual errors, publish normally. $0, Android off, RC1 incomplete, physical binaries withheld.


## Wayland observer failure preserved and repaired

977be3f/run49113144924 failed both ARM64/job151077313670 and AMD64/job151077313890. Originals/screenshots preserved. Guest native input device was registered; no authentication/Wayland pass inferred. New observer inherited Type=oneshot under graphical.target while waiting for greeter/session, and its output stayed in journald rather than serial artifacts. This prevented useful error evidence and coupled target completion to observer exit.

Fixture-only correction uses Type=simple, requires actual system graphical.target active, routes stdout/stderr to architecture serial TTY and records phase/probe failures without secrets. All native PAM wrong/correct login, real Wayland type/socket/current-PID startup, native Settings, lock negative/positive and fsck requirements retained; no deadline increase, policy/kernel change or default-product routing claim. Three structural regressions pass; actual retry required. EFI49113128765 remains running independently. Preserve current ARM image49088339109 and qualified x86 image9898bab7; no image/kernel repeats. $0, Android off, RC1 incomplete.


## Trusted Secure Boot asset inventory — 2026-12-13

0f768dc/run49113520595/job151078505055 completed authenticated Debian snapshot download and PE/copyright inspection. Signed shim and Debian-signed GRUB/gcd assets and pre-enrolled OVMF test variables are available from trusted repositories; original metadata, paths, SHA256 and licenses preserved under hardware/build020-evidence/0f768dc-49113520595/secureboot-assets/. Unsigned monolithic assets are also present and correctly reported. sbverify --list can exit0 for an unsigned file; inspection exit status is NOT cryptographic verification or a Secure Boot pass.

Remaining: integrate/test a complete firmware-to-shim-to-GRUB-to-kernel chain, actual SecureBoot=1/SetupMode=0 and negative rejection checks, then signed installed fallback chain without NVRAM writes. No binary released or kernel signing-policy change. This x86 UEFI work does not establish Chromebook Depthcharge/vboot acceptance; board firmware policy after reset remains unknown. EFI49113128765 and Wayland49113144924 continue independently; no duplicate dispatch. $0, RC1 incomplete, Android off.


## Active EFI and Wayland runtime gates

**49113128765** native EFI retry and **49113144924** dual-architecture Wayland runtime test active on exact **977be3feb3205ba66e4097caa14938bad9ed40b3**, after both Linux component suites49112804911 PASSED. Distinct gates, no duplicates. EFI uses qualified9898bab7 image; Wayland uses private marked-QEMU native keyboard/PAM/lock/protocol/Settings checks, no product routing claim. Capture completed original artifacts before repair. Separate secureboot-assets020 probe ready: signed Debian package/PE/copyright inventory only, not chain/boot success and not a Chromebook vboot solution. No kernel/Android/physical changes, $0, RC1 incomplete.


## Repaired EFI loader image qualified — 2026-12-13

4846286/run49111285029/job151071408042 PASSED exact whole-ISO repeat, ext4/FAT32 construction checks and all four BIOS/UEFI CD/virtual-USB boots, maintenance/isolation/hash checks and natural shutdown. Original reports preserved. New withheld ISO9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996; package/source inventory hashes unchanged. Four full-install checks repinned. Next actual firmware=uefi retry must verify native vendor+fallback loaders, installed boots/authentication/cold persistence/fsck; not passed by image-only tests.

Separate Wayland fixture is ready for native ARM64/AMD64 GDM login, actual user Wayland/Settings and native lock controls using guarded guest keyboard. Product default registration/persistence still open. Preserve successful current-source ARM image49088339109 and all earlier native BIOS/desktop tests; no unchanged ARM/kernel rebuild. RC1 incomplete, Android off, $0, binaries withheld.


## Native Wayland qualification fixture prepared — 2026-12-13

Confirmed product registration gap: build-rootfs diverts upstream X/Wayland entries and registers only the JR X11 selector. Do not claim default GNOME Wayland qualified. Before changing existing product/session routing, add separate ARM64/AMD64 fixture: unchanged product runtime, private GNOME Wayland entry, ordinary native GDM defaults with no autologin/Wayland-disable override, actual PAM negative/positive login, logind Type=wayland/current-PID GNOME protocol/socket checks, real native Settings accessible window and negative/positive native lock authentication, natural shutdown/fsck.

Guest-only uinput keyboard uses ordinary matching packaged module, requires marked QEMU before any device access and verifies exact virtual input device; passwords remain in memory and normal PAM dialogs. No privileged unlock, PAM/Polkit changes, kernel source/config changes or host input access. Private probe copies add Wayland display context and focused/enabled password readiness. Three structural regressions and generated shell syntax passed; no runtime pass yet. Product entry/default persistence and candidate-kernel/hardware Wayland remain separate gates. Existing EFI repaired-image49111285029 continues independently, no duplicate. $0, Android off, RC1 incomplete.


## Active repaired EFI image qualification

**49111285029** active on exact **484628681d4a231530474da3d11ddc54288e0901**, after both architecture regression49110937918 PASSED. Repair only EFI loader wrapper conflict; retain --no-nvram and native Calamares fallback, require identical vendor/fallback PE files. On completion import JOB live-media-x86, obtain new hash, repin four full-install checks and then retry firmware=uefi once after verified push. Oldc599 source pin is not valid for changed wrapper. Preserve current ARM qualification49088339109; its deployed runtime/kernel/DT sources were not changed by this EFI-only repair. Genuine ARM GNOME1920x1080 screenshot packaged docs/screenshots/build020-current-arm64-gnome.zip (QEMU, not physical/Wayland). No other qualification repeat. $0, Android off, RC1 incomplete.


## Overnight ARM PASS; confirmed EFI loader repair — 2026-12-13

ARM d239436/run49088339109/job150998925856 PASSED current-source payload identity, unchanged kernel/config/systemd guards, actual same-build Lite and GNOME/security/fsck, clean board FIT/GPT composition, exact isolated DT and tested-kernel extraction, IMG/BIN byte identity. Originals preserved. Withheld ARM IMG/BIN SHA570faf5094576faafb4367a324b7a244eb3cb1a30a4d245c7af5747b3b0de5fb; FIT50207b3214c943e4a0ae32d6bd317c842774c9cdbf05c7176d68ba0bdacb9e5d; isolated DT unchanged3d9482a3. Generic ARM QEMU and offline board composition are not physical boot, firmware acceptance, Recovery Utility writing or native board-installer qualification. Android ARM remains unresolved.

EFI29842fc/run49087426741/job150996081616 FAILED after actual EFI-mode source startup and native installation advanced. Exact native traceback: Calamares fallback-copy expected /boot/efi/EFI/debian/grubx64.efi, absent because our wrapper appended --removable (GRUB created only fallback). Repair retains --no-nvram, lets native GRUB create vendor loader and native Calamares perform configured fallback copy. Keep installEFIFallback=true; strengthen installed ESP checks to require byte-identical PE vendor/fallback loaders. No authentication/storage/signing policy relaxation. Five profile and four full-fixture local regressions passed. Changed image needs new checksum/repeat/boot qualification before full EFI retry; oldc599 pin is not valid for changed wrapper. Do not repeat ARM kernel/unchanged gates. $0, RC1 incomplete, Android off, physical binaries withheld.


## Active current-source ARM qualification

**49088339109** IN PROGRESS on exact **d23943603fc48df62f4e533defcdd0203e29d38a**, after both architecture component49088039746 PASSED. Mandatory Lite+GNOME/security/fsck and unchanged kernel/config/systemd/isolated-DT guards before composition; reports only. Do not duplicate. Dispatch succeeded but the first listing was briefly empty, causing local monitor IndexError; existing run was then located and verified, no second dispatch. EFI49087426741 remains independently active on29842fc. Import ARM completed job as obiwan-current-source-composition (add ignored helper allowlist), EFI as calamares-full-disk. Android off, $0, RC1 incomplete, all physical/release gates preserved.


## Current-source Obiwan qualification prepared — 2026-12-13

Primary ARM target: existing clean research composition uses frozen6217e5b. Add separate current-source workflow, preserving original frozen workflow/manifest and all earlier evidence. Require exact unchanged kernel source/config/tooling Git tree87a1bd1b215713b9c17499ca21a91cc525c3d8b4 before compilation; preserve exact four qualified config/reference/systemd binary hashes and compare every deployed JR Python runtime member to current checkout. A changed rootfs explicitly does NOT inherit historical runtime passes. Both real same-build Lite and GNOME/security/fsck are mandatory before clean FIT/GPT/IMG composition, with exact isolated DT and tested-kernel extraction guards, reports only.

No matching distributable kernel/module binaries/private signing key were retained from the earlier ephemeral job; hashes alone cannot compose a current image. Use existing compiler cache, same unchanged source/config and a fresh per-build private certificate, followed by actual runtime qualification. No private key upload/reuse, no source/kernel/DT/Android changes, no physical release or firmware acceptance claim. Two new structural regression tests plus original frozen-plan guard pass; ARM64/AMD64 Linux regression added before costly dispatch. Board-specific external installer and physical policy/writer/UFS/peripheral gates remain open. EFI49087426741 continues independently. $0, RC1 incomplete.


## Owner instructions and scope

Continue Build 020 RC1 from the existing checkout and repair branch `build-020-qualification-fix`. Do not restart, initialize a repository, discard local work, force-push, overwrite remote history, or begin Build 021 before RC1 software acceptance passes. Preserve original `build-020` at `ecb42614d77c6b06c545d0e52e67036dfcabfb5b`.

Conserve usage: read this short checkpoint first, then only relevant continuity/evidence. Batch independent checks, use local scripts for repetition, avoid redundant analysis/builds and repeat tests only when affected by a change or demonstrated failure. Continue autonomously where authorized. Spend $0; do not buy credits/services or install ThinkPad system dependencies without approval.

Do not modify Chromebook firmware, settings/security protections or physical disks/internal UFS. Do not bypass permissions, device management or automatic approval. No kernel source/config, overlay source or Android runtime code changes in this pass. Android remains disabled at startup; preserve existing x86 functionality. Keep physical boot binaries withheld until all applicable gates pass.

Target: Obiwan Rev 3 / Skywalker, MT8189 ARM64, SKU `0x20003`, FW_CONFIG `0x42400000`. Preserve standard keyboard/RT5682S/RT1019P overlays and isolation of UFS `112b0000.ufshci` (`ufshcd-mtk`). Firmware permissions after reset are unknown. Do not use crossystem/flashrom probing; earlier diagnostics unexpectedly invoked flashrom.

Publish verified source/evidence normally to the repair branch and verify remote accessibility. This linked workspace currently has detached HEAD; use a normal non-force HEAD:refs/heads/build-020-qualification-fix push after checking remote ancestry, not an absent local branch ref. Maintain PROJECT_MEMORY.md, BUILD_LOG.md, ROADMAP.md, KNOWN_ISSUES.md and README.md. Record real passes/failures/skips/simulations/untested scope. Never infer bootability/hardware compatibility from an image hash or a process PID, or present mockups as OS screenshots. Do not declare Stable without physical validation.


## Current checkpoint — read this before building

- Published implementation29842fc; current source/evidence commit may be newer. Detached HEAD; normal non-force HEAD:refs/heads/build-020-qualification-fix push only. Check remote ancestry before publishing.
- **EFI native installation49087426741 active on exact29842fcf63f4ee6f7935d1d78ad0fee4d89a53ed**. Inputs firmware=uefi. Both ARM64/AMD64 component suites49087136191 PASSED before dispatch. Do not duplicate/cancel. On completion import JOB calamares-full-disk and inspect actual result, firmware/ESP/native authentication/cold-restart/fsck evidence. No EFI installation/Secure Boot pass inferred.
- **BIOS installed cold restart49084482848/job150986681143 on828dd19 PASSED** actual native installation, two real boots of the same installed disk, wrong/correct native PAM authentication and JR Lite desktop each time, distinct kernel boot IDs, stable machine/account ID, persisted Lite selection and user-owned sentinel, natural poweroff and final read-only ext4 fsck. This is a cold power cycle; guest-initiated systemctl reboot remains unqualified. Old product ISO3ffcbcd9; originals imported.
- **Latest withheld x86 ISO** c599731526f233610bf808907c98de6c516826da2ca5164b9c120c44cd76e834 qualified c597ea2/49085433125/job150989672955: actual ext4/FAT32 regular-file format/fsck, exact whole-ISO repeat, all four BIOS/UEFI CD/virtual-USB boots, live maintenance/isolation/sentinel/media checks and natural shutdown. Package inventory68c19336ec882162fdbba53ed540c114fd5e269b2fec8046330cd263c5916153. All four full-install pins updated. No image/kernel repeat unless affected.
- **Native FAT32 prerequisite49084891441/job150987952480 PASSED** matching KPMCore main/worker create/check false before signed dosfstools4.2-1.2, true after; actual96MiB regular-file format/fsck. Integrated dosfstools in product/fixture, fail-closed native tool guards and real construction preflight. Earlier probe49084602510 failed missing native D-Bus/Polkit and is preserved accurately; no authorization relaxation adopted.
- Prior native installed password/desktop/fsck49081230098 onfc20505 PASSED; actual Finish49075815420 PASS. Original PNGs and screenshot ZIPs under docs/screenshots/build020-dec13-*. Private QA disks/credentials/observers never distributed. Native test credentials use192-bit randomness/mixed classes,100 actual native-dictionary samples passed49075699317. Preserve PAM/Polkit, weak-input rejection, no autologin and explicit final Install Now confirmation.
- Fixture-only EFI test uses readonly OVMF code, actual /sys/firmware/efi guards, native GPT/ESP/removable loader verification, two installed password boots and read-only ext4/FAT32 checks. Explicitly selected JR session and private Xorg/a11y observation do not qualify production default Wayland/session or Secure Boot. Invalid board modes fail before fixture creation; generic GRUB is not an Obiwan backend.

## Exact remaining tasks

1. Check active EFI run49087426741 sparsely; import completed job with .jr-tools/import_runtime.py JOB calamares-full-disk. Resolve only demonstrated failures. Preserve every original failure and successful scope. No pass from a hash/PID/partial stage.
2. Qualify guest-initiated restart, interruption/recovery/retry, default live/installed first-account and Wayland/session paths as applicable. Prior actual2,485,125,120-byte copier cancel/retry/hash/boot/reboot/fsck48903291452 is a regular-file copier, not native disk installation.
3. Remaining software gates in docs/build020-acceptance-current.md: actual manual package upgrade/failure recovery/protected compatibility families; x86 Secure Boot signed chain; source/license inventories; final source/image identity/reproducibility; final performance/stability/live-account integration. Historical rootfs AppStream cache divergence remains unresolved despite later exact repeat passes; no cache normalization/deletion adopted. Preserve prior browser/App Center/GNOME/Lite/auth/Android evidence; no redundant replay unless affected.
4. Primary **Obiwan ARM64** remains separate: board-specific native external installer/backend not implemented, latest source image integration/identity pending. Frozen6217e5b ARM research image and actual kernel/Lite/GNOME/security/fsck/offline FIT/GPT/DT/IMG-BIN checks passed9c80379/48985559929. No kernel/overlay/Android source changes this pass. Do not substitute PC GRUB or infer board boot from generic QEMU. Keep standard keyboard/RT5682S/RT1019P and UFS112b0000.ufshci isolation.
5. Physical gates: current firmware/external-boot/key policy after reset unknown; actual Recovery Utility writer/readback, physical UFS/peripherals/power/thermal/recovery evidence unavailable. No crossystem/flashrom, no physical writes/settings changes authorized. Developer-key FIT signature is not Google firmware acceptance; matching IMG/BIN hashes are not writer qualification. Existing instructions docs/build020-installation-and-recovery.md. Binaries withheld; no Stable or physical compatibility claims.
6. Update continuity/source/evidence, capture genuine relevant screenshots, push normally and verify remote. Wait for completed push before dispatch and verify exact run SHA. Budget$0, Android off, RC1 incomplete; Build021 deferred until software acceptance.

## Evidence continuity

Full prior checkpoint bytes archived at docs/continuity/AGENTS-build020-through-29842fc.md; SHA256 f23ee2e355129aae05634b2d4e8923aa60c1c92cecfe4d04efbf0ab79bb1c043. Historical active/pending notes there are superseded above. Earlier through97ac3c8 and through0c83f48 archives unchanged. Read only relevant evidence. Preserve original build-020 at ecb42614d77c6b06c545d0e52e67036dfcabfb5b.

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

