# JR OS Lite development

## FAT32-ready image qualified; EFI native installation gate prepared

 c597ea2/run49085433125/job150989672955 PASSED real ext4/FAT32 regular-file preflights, exact whole-ISO repeat, all four BIOS/UEFI CD/virtual-USB boots, live maintenance/isolation/hash checks and natural shutdown. Original evidence preserved. New withheld ISO SHA256 c599731526f233610bf808907c98de6c516826da2ca5164b9c120c44cd76e834; package inventory68c19336ec882162fdbba53ed540c114fd5e269b2fec8046330cd263c5916153. Four full-install pins updated. Prior3ffcbcd9 evidence remains valid only for older product.

Next private workflow accepts explicit bios/uefi mode; UEFI uses only readonly OVMF code, native firmware detection, native GUI confirmation, GPT/ESP and removable EFI loader checks, two actual installed authenticated boots and read-only ext4/FAT32 fsck. No firmware-variable writes authorized or generic GRUB on Obiwan; invalid board modes fail before fixture creation. Four targeted fixture regressions/shell syntax passed. EFI installation and Secure Boot not passed yet. Cold restart49084482848 remains active on frozen828dd19, no duplicate. Product changes only dosfstools/prerequisite guards already qualified; no kernel/DT/Android code changes. Primary Obiwan and remaining RC1 gates remain open; $0, Android off, binaries withheld.


## Current two independent qualifications

- Cold restart **49084482848** on frozen **828dd19b81d1ab9701dde1a951dba9a03082c6bc**, old qualified ISO3ffcbcd9: active. Installs once, two authenticated boots, identity/preference/user-file persistence/fsck. Do not duplicate. Both architecture component49084216594 passed.
- Changed FAT32-ready image **49085433125** on **c597ea2ef49327bdff16c0c71a11a948cd1031c5**: active, dispatched only after both architecture component49085147980 PASSED. Obtain new actual SHA/repeat/four-way boot evidence before repinning any new full-install. No new install against old3ff pin on changed product.
Native EFI prerequisites49084891441 passed and preserved. No kernel/overlay/Android source changes. Physical binaries withheld, Android off, $0, RC1 incomplete; primary ARM/default Wayland/EFI/Secure Boot/recovery/update/release gates still open. Import completed jobs using .jr-tools/import_runtime.py JOB calamares-full-disk or live-media-x86.


## Native EFI filesystem prerequisite qualified and integrated

Targeted a357aa8/run49084891441/job150987952480 PASSED actual matching KPMCore FAT32 support before/after signed dosfstools4.2-1.2: create/check false before, true after in main/worker threads, plus actual96MiB regular-file FAT32 format/read-only fsck. Required normal packaged D-Bus/Polkit services; earlier missing-socket diagnostic preserved as FAILED. No permissive policy. Actual ISO inventory confirmed dosfstools absent.

Integrate dosfstools into Calamares product/private fixture, require native mkfs.fat/fsck.fat before configuration, and extend real construction regular-file preflight to FAT32. Five profile and three full-fixture regressions initially passed; one of two fixture regressions initially failed because its required-dependency assertion still expected the old list. Updated it to require dosfstools as well; both fixture tests then PASSED. This changes the image: qualify new exact repeat/boot hash before repinning full-install. Do NOT dispatch new full-install using old3ffcbcd9 with changed product. Active cold-restart49084482848 remains valid on frozen828dd19 old product and must be left running. EFI installation/boot and Secure Boot remain unqualified. No ARM/DT/kernel/Android changes; primary Obiwan gates remain open; RC1 incomplete; $0.


Independent EFI tool probe49084602510/job150987072110 compiled successfully but FAILED its after-install capability assertion because native KPMCore helper had no system D-Bus/Polkit service. Before/after false with explicit missing-socket errors; not proof dosfstools is ineffective. Originals preserved. Repair diagnostic to run normal packaged D-Bus/Polkit like earlier qualified KPMCore probe; no permissive rules or product changes. Cold-restart49084482848 remains active independently; do not duplicate.


## Active cold-restart qualification and independent EFI prerequisite probe

**49084482848** IN PROGRESS on exact **828dd19b81d1ab9701dde1a951dba9a03082c6bc**, after both architecture component run49084216594 PASSED. No duplicate. It installs once, authenticates on two real boots of the same private disk, checks stable identity/user file/mode preference and final fsck. Preserve prior actual password/desktop pass49081230098. Independent efi-tools020 diagnostic is ready: compile matching native KPMCore FAT32 before/after signed dosfstools, actual96MiB regular-file format/fsck, no physical devices or product changes. ISO inventory confirmed dosfstools absent; do not attempt EFI installation before its prerequisite is qualified/integrated. Current ISO3ffcbcd9 unchanged. $0, RC1 incomplete, primary ARM/default Wayland/firmware/recovery and remaining gates still open.


## Installed cold-restart gate prepared

Preserve native installed authentication/desktop/fsck pass49081230098 and both-architecture component49080958257. New fixture boots the same installed disk twice with natural poweroff between, requiring actual PAM negative/positive login and JR desktop on both boots, different kernel boot IDs, stable machine/account identity, persisted Lite preference and user-owned sentinel. This is a cold power-cycle gate, not a guest-initiated systemctl reboot claim. Strict natural shutdown handling remains unchanged; capture allowlist adds only installer-restarted. Three local fixture regressions and shell syntax passed. Product image3ffcbcd9 unchanged; no image/kernel repeats. Next await existing Linux regressions then dispatch one full install/cold-restart workflow. RC1 remains incomplete, Android off, $0.


## Installed native password desktop PASS — 2026-12-13

fc20505/run49081230098/job150976504905 PASSED native installation, BIOS/GRUB boot from installed disk only, visible GDM target account, actual PAM wrong-password rejection and correct-password login, official JR selector, real JR Lite Xorg desktop, no simultaneous user GNOME, no autologin, natural shutdown and read-only filesystem integrity. Original reports/PNGs preserved; genuine installed first-setup/desktop screenshot047 in docs/screenshots/build020-dec13-installed-password-desktop.zip with hashes. Both architecture component suites49080958257 passed. Actual source image3ffcbcd9 unchanged.

Scope: private target Xorg/accessibility observer and explicitly selected official JR session, not production default Wayland/session or physical hardware. Next qualify restart/password-login/persisted desktop preference on the same installed disk, then EFI/recovery and remaining RC1 gates. Actual ISO inventory lacks dosfstools, an identified EFI filesystem prerequisite requiring targeted native qualification before EFI installation. Primary Obiwan board backend/firmware/Recovery Utility/physical and security/update/release gates remain open. No Android/kernel/firmware changes, Android off, binaries withheld, $0, RC1 incomplete.


## Current active input-tool repair qualification

**49081230098** active on exact published **fc20505a86fc15107520374ace184d39ac62557f**, after both ARM64/AMD64 component suites **49080958257 PASSED**. Single full-install/password-login retry; no duplicate. Fix preserves xdotool executable mode with copy2, asserts execute bits/dependencies and reports actual display-probe errors. Prior49078162868 failed private display probe but genuine PNG065 confirms installed GDM/account visible. Native password login still not passed. Preserve first actual install/BIOS-GDM/account/fsck49075815420 and unchanged image3ffcbcd9. On completion import JOB calamares-full-disk and diagnose actual outcome. $0, RC1 incomplete, primary ARM and remaining gates open.


## Installed visible greeter confirmed; input-tool fixture repair

301b81d/run49078162868/job150966876022 completed native installation and BIOS/GRUB/GDM/account checks, then FAILED at display-probe automation. Genuine installed PNG065 visibly shows GDM with JR Target Test. No password-authentication pass. Private fixture copied xdotool with copyfile (new file0644), losing execute permission. Narrow repair uses copy2, asserts executable bits and native chroot ldd dependencies before boot. Display-probe errors now reported once without passwords. No deadline/authentication/product/kernel change; ISO3ffcbcd9 unchanged. Three targeted local fixture regressions PASSED. Originals preserved. Continue actual password gate; preserve earlier full install/fsck pass49075815420; no boot image/kernel replay. RC1 incomplete, Android off, $0, physical gates remain.


## Active installed password-login qualification

**49078162868** IN PROGRESS on exact published **301b81dfe942cbfd437a8216c24fb958ffa29697**. Do not duplicate/cancel. First actual installation/BIOS-GDM/account/fsck49075815420 already passed and preserved. This new run adds private installed Xorg/a11y native wrong/correct-password authentication and genuine JR Lite desktop. Product ISO3ffcbcd9 unchanged, no image/kernel repeat. On completion import JOB calamares-full-disk; inspect actual error or native success markers and screenshots. No authentication/visible greeter pass inferred. $0; primary ARM/default Wayland/EFI/reboot/recovery and other RC1 gates remain open.


## Next installed authentication gate prepared

Preserve first native install/BIOS-GDM/account/fsck pass49075815420. Fixture now attempts real visible greeter, native PAM wrong-password rejection, correct-password login, official JR selector and actual Lite desktop readiness. Private QEMU fw_cfg carries random source credential as root-only volatile data, never an installed password file or log/argument. Explicit JR session preference through AccountsService; Xorg and packaged greeter accessibility test fragment only in private target copy. This does not qualify production default Wayland/session selection. No PAM/Polkit/automatic-login or kernel changes. Three targeted fixture regressions and shell syntax pass. Product ISO3ffcbcd9 unchanged; do not repeat image/kernel tests. Dispatch full-install once after published source; preserve all results accurately.


## First actual native installation PASS — 2026-12-13

5dd3f8f/run49075815420/job150959473703 PASSED actual native GUI confirmation/disk installation, exact installed JR/kernel file identities, BIOS/GRUB boot from only installed disk, GDM/graphical.target service and password-account/no-autologin assertions, normal shutdown and read-only ext4 fsck. Source SquashFS769622016 bytes; actual installed used1831079936 bytes on16GiB target. This differs from historical2.49GB regular-file copy test. Private QA observer added after install; no disk binaries published. Original reports/PNGs preserved; actual Finish screenshot160 archived in docs/screenshots/build020-dec13-native-install-completed.zip with hashes/provenance.

Installed frames are black at the early service-ready observer; do NOT claim visible greeter or desktop authentication. Next gate: actual GDM UI readiness, negative/positive native password authentication, JR session, reboot/EFI/recovery. Primary Obiwan board-specific installer/latest image/firmware/Recovery Utility/physical qualification and remaining RC1 release/security/update gates remain open. Product ISO3ffcbcd9 unchanged. Android off; RC1 incomplete; $0; no Build021.


## Credential fixture qualified; actual retry active

Native actual-generator test5dd3f8f/run49075699317/job150959103829 PASSED100 distinct high-entropy mixed-class private credentials through matching snapshot cracklib; weak input still rejected and no policy/account changes. Original job log/provenance preserved. Full native installation **49075815420** IN PROGRESS on exact **5dd3f8f77d28e5b4e18eef3976829c32eaaad1c3**. Product image unchanged3ffcbcd91864d179aa135bb2573b20b8fface32e901dcdd9e6394c17169ded3a; no duplicate image/kernel qualification. Check sparsely, import completed JOB calamares-full-disk, diagnose only actual failures. No installation/installed boot/authentication pass inferred. $0, RC1 incomplete, Android off, physical binaries withheld, Build021 deferred.


## Native test credential rejection — 2026-12-13

Full retry49073828670/job150953216959 on d97e70f FAILED before installation at native Users Next. Actual PNG147 reports password too simplistic/systematic; weak-input rejection passed. No target installation/installed boot pass. Original evidence preserved. Fixture-only repair generates 192-bit random URL-safe input with mixed-class prefix/suffix instead of random hexadecimal alone, prechecks the actual private credential with native FascistCheck before UI, and uses existing native-auth typing pace80ms. No credentials logged, no public fixed password, no policy change. Three local fixture regressions pass. Cheap targeted actual-generator/native-dictionary workflow precedes full install; product ISO3ffcbcd9 unchanged, no image/kernel repeat needed.


## Active full native installation retry

**49073828670** IN PROGRESS on exact published **d97e70fdd180f2341014e5d53d388430f4131431**. Qualified source ISO **3ffcbcd91864d179aa135bb2573b20b8fface32e901dcdd9e6394c17169ded3a** pinned in all four fixture/workflow checks. No duplicate dispatch. On completion import JOB calamares-full-disk; inspect native completion then actual BIOS/GRUB/GDM/account/fsck independently. Human password login/desktop, EFI/recovery, primary ARM installer/firmware/physical and remaining acceptance gates still open. Preserve passing cleanup49072077461 and changed-image49072603440; no repeat unless affected. $0, Android off, Build021 deferred.


## Cleanup-repaired image qualified — 2026-12-13

1e0b047/run49072603440/job150949396096 PASSED exact whole-ISO repeat and all four BIOS/UEFI CD/virtual-USB boots, live maintenance guards, sentinel/media preservation and natural shutdown. Original evidence imported. New withheld ISO SHA256 3ffcbcd91864d179aa135bb2573b20b8fface32e901dcdd9e6394c17169ded3a; package/source inventory hashes unchanged. Four full-install pins now use this exact source. Native cleanup separately passed actual APT removal/protected-state preservation49072077461. Next full-install retry only after verified push; no installed boot/authentication pass yet. RC1 incomplete; Obiwan installer/firmware/physical qualification remains separate; Android off; $0.

## Actual cleanup repair qualified — 2026-12-13

1e0b047/run49072077461/job150947730860 PASSED actual native APT removal/maintainer scripts after simulation. Only installed live-boot, live-boot-initramfs-tools, calamares and calamares-settings-debian removed; all protected versions/states and exact APT compatibility policy unchanged. Originals preserved under hardware/build020-evidence/1e0b047-49072077461/installer-cleanup/. Root cause proven by original diagnostic49071424120: absent live-config/live-config-systemd caused APT100. Five local profile regressions pass. Changed-image qualification **49072603440** IN PROGRESS on exact1e0b047; do not duplicate. Import completed job as live-media-x86. obtain new SHA before repinning/repeating actual full installation. No full installation/installed boot/authentication pass inferred. Primary Obiwan ARM installer and physical gates remain open. Android off; $0; RC1 incomplete.

## Confirmed cleanup repair pending targeted execution

002a124 repairs exact reproduced APT100: live-config/live-config-systemd are absent from the actual image/index. Cleanup now removes only installed live-boot, live-boot-initramfs-tools, calamares and calamares-settings-debian. Five profile regressions passed. Targeted installer-cleanup workflow now executes real removal after simulation and verifies protected package versions/status/policy unchanged. Dispatch once, then qualify changed ISO hash/repeat/boot and actual installation only after targeted success. No force/autoremove/policy changes. Old image hash is not valid for changed configuration. $0, RC1 incomplete.

## Owner instructions and scope

Continue Build 020 RC1 from the existing checkout and repair branch `build-020-qualification-fix`. Do not restart, initialize a repository, discard local work, force-push, overwrite remote history, or begin Build 021 before RC1 software acceptance passes. Preserve original `build-020` at `ecb42614d77c6b06c545d0e52e67036dfcabfb5b`.

Conserve usage: read this short checkpoint first, then only relevant continuity/evidence. Batch independent checks, use local scripts for repetition, avoid redundant analysis/builds and repeat tests only when affected by a change or demonstrated failure. Continue autonomously where authorized. Spend $0; do not buy credits/services or install ThinkPad system dependencies without approval.

Do not modify Chromebook firmware, settings/security protections or physical disks/internal UFS. Do not bypass permissions, device management or automatic approval. No kernel source/config, overlay source or Android runtime code changes in this pass. Android remains disabled at startup; preserve existing x86 functionality. Keep physical boot binaries withheld until all applicable gates pass.

Target: Obiwan Rev 3 / Skywalker, MT8189 ARM64, SKU `0x20003`, FW_CONFIG `0x42400000`. Preserve standard keyboard/RT5682S/RT1019P overlays and isolation of UFS `112b0000.ufshci` (`ufshcd-mtk`). Firmware permissions after reset are unknown. Do not use crossystem/flashrom probing; earlier diagnostics unexpectedly invoked flashrom.

Publish verified source/evidence normally to the repair branch and verify remote accessibility. This linked workspace currently has detached HEAD; use a normal non-force HEAD:refs/heads/build-020-qualification-fix push after checking remote ancestry, not an absent local branch ref. Maintain PROJECT_MEMORY.md, BUILD_LOG.md, ROADMAP.md, KNOWN_ISSUES.md and README.md. Record real passes/failures/skips/simulations/untested scope. Never infer bootability/hardware compatibility from an image hash or a process PID, or present mockups as OS screenshots. Do not declare Stable without physical validation.

## Actual installation failure — package cleanup diagnosis next

Run49069283764/job150938852200 on3482571 FAILED later at native packages job: apt-get --purge -q -y remove live-boot live-config live-config-systemd live-tools calamares calamares-settings-debian returned100. Exact actual screenshot178 preserved. Previous GRUB hook no longer blocks progression; no installed completion/boot/authentication pass. Originals imported hardware/build020-evidence/3482571-49069283764/calamares-full-disk/. New targeted installer-cleanup020.yml diagnostic reconstructs matching package stage only, then simulates unchanged native cleanup and preserves actual APT error/protected policy. No product repair selected until error proven. Dispatch after verified push; preserve successful image/kernel tests, no duplicate full-install run. $0, RC1 incomplete.

## Qualified offline-GRUB image — next actual installation

15d0cfc/run49067661025/job150933687564 PASSED exact ISO repeat, actual ext4 tool preflight, all four BIOS/UEFI CD/virtual-USB boots, native maintenance gating/isolation, unchanged sentinel/media hashes and natural shutdown. Both component architectures49067640971 passed. Original evidence imported. Exact withheld SHA761b9cba47ee80f0980bedcc5a097f190d6486bb5bec44dd07c75a94e985609d now pins workflow/generator/installed-boot-check/regression. Next: after verified completed push, dispatch actual install once, verify its commit, preserve actual outcome. New native offline hook and installed boot/authentication are not passed yet. Do not repeat unchanged image/kernel tests. RC1 incomplete, primary ARM board installer/firmware/physical gates remain open, Android off, $0.

## Current owner resume and confirmed bootloader blocker

Owner authorizes continued autonomous RC1 work across allowance reset; old low-usage stop notes are historical. Keep reasoning/tool use lean, no repeated CI polling, no Build021 until RC1 acceptance, $0. Source checkpoint275fa08 resumed. Completed run49051785004/job150882328483 FAILED later at Debian bootloader-config helper after actual SquashFS source preflight, native confirmation, ext4 creation/mount and unpacking advanced. Original PNG201 shows apt-get install grub-pc unavailable; exact Debian13.0.13 helper assumes a live package pool and re-enables os-prober. Original evidence and genuine progress/error PNGs imported; no installed boot/authentication pass.

Active changed-image qualification: run49067661025 on15d0cfc; both architecture component suites49067640971 PASSED. Do not dispatch a duplicate or use old6a7fc507 source pin for the changed product.

Narrow product repair replaces only that pool-specific process hook with a root-owned, fail-closed offline-input preflight. Explicit /etc/calamares/modules search first ensures descriptor precedence. Existing signed-repository GRUB binaries, native grubcfg/bootloader jobs, protected APT policy, confirmation/authentication and no-NVRAM wrapper retained. Missing defaults created; existing defaults preserved. Encrypted/LVM targets rejected pending separate qualification, no plaintext fallback. Ten local targeted regressions pass; runtime pending. Next: qualify changed Calamares ISO repeat/four-way boot, preserve new actual hash, repin full-install workflow/generator/boot-check/test, then run installation once. Do not dispatch full-install with old6a7fc507 pin against changed product. No unchanged ARM kernel/browser/desktop replay. Primary Obiwan image/backend/firmware/Recovery Utility/physical gates still open; $0. Read-only source audit from6217e5b found no kernel/overlay/Debian build-script changes; only6 conditional live-installer dispatch lines in shell.py and an unused cache-audit helper differ among runtime-side files. This is source comparison, not latest ARM image/installer or physical qualification.

## Current checkpoint — inspect existing CI before building

Published implementation: `15d0cfc8023e06bea8d77523d784c7acfdcdd08f`; confirm HEAD/remote. Latest completed full-install run: **49051785004**, FAILED at pool-specific GRUB helper; original reports/PNGs preserved. See current repair above. RC1 incomplete; $0 spent.

- **Qualified source ISO**: 5afe407/run49047726593/job150869100818 passed actual ext4 regular-file format/fsck, full byte-identical ISO repeat, all four BIOS/UEFI CD/virtual-USB boots, native live-maintenance conditions, unchanged sentinel/media SHA, machine identity and natural shutdown. Exact SHA256 `6a7fc507dc44593f539914934b496fb18f19e555174f52beedb04b67482370a2`, pinned in workflow/generator/boot-check/test. Binaries withheld. Do not rerun unchanged image/kernel gates.

- **Confirmed required-dependency repair**: e2fsprogs was absent. Compiled native KPMCore main/worker probe 6a24137/49046682256 proved ext4 create/check false before signed installation, true after; output/parser valid throughout. Real installer 4d0c7c5/49049524984/job150874960402 then successfully created/formatted/mounted the virtual ext4 target, but overall FAILED at unpackfs because the direct-kernel fixture had not loaded SquashFS.

- **Current fixture repair**: ordinary matching packaged loop/squashfs modules, real /proc/filesystems support and actual read-only loop mount of the qualified source before destructive confirmation. No kernel/config/policy changes or validation bypass. Stock modules already copied; kmod already present, now explicit. Five targeted local fixture regressions passed. Runtime SquashFS preflight passed at49051785004; later offline-GRUB hook failure remains. Installed boot/authentication not passed.

- **Storage isolation**: live-marker conditions gate e2scrub_all.timer/service and e2scrub_reap.service; native skipped/inactive checks passed all four image boots. Installer removes marker, preserving installed maintenance. Exact package cron skips systemd; udev rule hides scrub snapshots, not a maintenance trigger. Preserve actual native authentication and explicit final confirmation.

- **Preserved other evidence**: mandatory review fixes; native GNOME/Lite switching/locking/account setup; App Center/browser native transactions; Firefox reboot 48906637857 and Chromium reboot 48977079574 on both architectures. Actual 2,485,125,120-byte GUI copy/cancel/retry/hash/boot/reboot/fsck at 6217e5b/48903291452 is a **regular-file copier**, not disk installation.

- **ARM research image**: frozen6217e5b product/new actual kernel, Lite/GNOME/security/fsck, visible GNOME1920x1080 and offline FIT/GPT/DT/tested-kernel/IMG-BIN identity passed 9c80379/48985559929. Preserve keyboard/audio/UFS isolation. Latest-source identity, firmware/Recovery Utility/physical hardware remain separate gates; no kernel rebuild unless actually affected.

- Original failed GUI runs and genuine screenshots/checksum provenance remain under hardware/build020-evidence/. Screenshots ZIP build020-dec12-password-validated.zip SHA256 `b6cfbd70cf6b35ccbbedde30cf9272a3e466a2c31f394d445e5bd8035c9d7a4f`. Never publish private installer-source/target images: CI credentials/autologin/QA observers are not distributable.

## Exact continuation tasks

1. Check the current changed-image qualification before any new dispatch; preserve its new hash and only then repin full-install sources. Run49051785004/job150882328483 is completed FAILED and already imported. Helper validates original artifact SHA, keeps original reports/selected PNGs only. Do not infer installation/boot from PID, hash or a partial stage. Mark passes/failures/cancellations/skips precisely.

2. Resolve only demonstrated failures. After actual installation passes, qualify real installed password login/JR desktop, reboot/UEFI, interrupted installation/recovery and filesystem integrity. Keep native PAM/Polkit, package verification, kernel protections and confirmation. ARM board-specific installer backend is not implemented; do not substitute generic GRUB for Depthcharge.

3. Complete remaining software gates in docs/build020-acceptance-current.md: actual manual upgrades/failure recovery/protected compatibility packages, source/license inventories, final source/image identity/reproducibility, x86 Secure Boot chain, final performance/stability/live-account integration. Historical rootfs AppStream cache divergence remains unresolved despite later exact repeat passes; no cache normalization/deletion adopted.

4. Preserve existing screenshots, capture genuine new UI where relevant, update continuity files, publish normally and verify remote. Wait for push completion **before dispatch** and verify run SHA; stale pre-push dispatch49049457996 was cancelled after checking wrong commit, never counted as a pass.

5. Physical gates remain: reset firmware policy/authorized external boot, actual Recovery Utility writer/readback, hardware UFS isolation/peripherals/power/thermal/recovery. No crossystem/flashrom. No physical writes or settings changes authorized. Installation/recovery instructions: docs/build020-installation-and-recovery.md. No release of unqualified binaries or Stable claim.

## Continuity archive

The full pre-shortening AGENTS notes are preserved byte-for-byte at `docs/continuity/AGENTS-build020-through-97ac3c8.md` (SHA256 095e0161cea4c5db2903d1f427f4d6a795f46bb6e479d4713acb4d4267b197be). Earlier archive `docs/continuity/AGENTS-build020-through-0c83f48.md` remains untouched (SHA25649837b426fa86c50c7a2e48360aa2e10807e2b68186bc3a7a07983d91639fc61). Archive pending/low-usage notes are historical, superseded by current owner resume. Read only relevant evidence; conserve usage.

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

