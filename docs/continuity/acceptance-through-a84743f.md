# Build 020 RC1 acceptance and installer formats

## EFI observer and Secure Boot package failure preserved; targeted repairs

ed5040a/EFI49118594819/job151094500970 FAILED before installation completion: bounded read-only --installer AT-SPI probe exceeded40 seconds while native UI screenshots progressed from partition flags1% to mounting3%. Exact original reports/PNGs preserved under hardware/build020-evidence/ed5040a-49118594819/. No native install/boot/fsck pass inferred. Prune unshown Qt installer wizard descendants and retry only read-only TimeoutExpired while native installer still exists, within unchanged900-second overall completion deadline. Real native failure/installer exit still fails; final Finish, authentication and fsck assertions unchanged. Five full-fixture and two GUI-fixture regressions passed locally. Installer workflow freezes qualified product176372a/ISO9898bab7 while current fixture tests the repair; it does not qualify the newer Wayland payload.

SecureBoot99ad73a/49120796395/job151101415414 FAILED before boot: download-only request omitted dependency shim-helpers-amd64-signed providing pinned mmx64.efi.signed. Add explicit signed helper and common license package downloads; retain asset hashes and signature/lockdown assertions. Original host reports preserved; no Secure Boot pass inferred. Three focused component tests and two unaffected Firefox observer tests passed locally. Product f8e7c91 component49121243515 PASSED both Linux architectures; automatic ARM desktop49121243528 and freshly dispatched dual-architecture product Wayland/switch test remain active. Do not duplicate; locate run by exact f8e7c91 SHA. Android off, $0, RC1 incomplete, binary release blocked.

## Product Wayland routing and repeated-switch qualification prepared

Register genuine jr-wayland.desktop from the existing GNOME launcher; jr-os-lite remains alphabetically first for a new account. JR selector/setup now use the signed-in user native AccountsService setters with exact property readback before local preference commit; errors retain the current session, root cannot choose another account. A GNOME choice in the X11 first-login chooser returns to GDM for a real Wayland login instead of trying to convert an X11 child into Wayland. Explicit existing X11 GNOME fixture entry remains usable. No PAM/Polkit/autologin/locking changes.

Targeted Wayland fixture now requires byte-identical product entry (no replacement), tests the actual product preference function, then four real GNOME-Wayland/Lite-X11 transitions through normal password GDM login. Require different session IDs, same boot/shared user-owned sentinel, persisted selection and inactive compositor/service cleanup. Local mode/backend/fixture/manifest/external-root tests passed (GUI/POSIX-only cases explicitly skipped on Windows); Linux CI and real runtime tests required before claiming this feature works.

This changes deployed runtime/rootfs: earlier ARM image570faf50 and x86 ISO9898bab7 passes are preserved for their exact prior source, NOT inherited by this new payload. Do not rebuild image/kernel before targeted session gate passes. Existing EFI49118594819 and SecureBoot49120796395 stay active on their frozen checked-out source; no duplicates. Secure Boot component99ad73a dispatched after component49120658854 PASSED; reports only. Primary board installer/firmware/writer/physical/Android ARM gates remain open. Android off, $0, RC1 incomplete, binaries withheld.

## Wayland owned-preference and AMD visual PASS; Secure Boot component prepared

ed5040a/run49118608273 PASSED ARM64/job151094544570 and AMD64/job151094544870. Native wrong/correct GDM login, actual Wayland session/socket/Settings, ordinary-user native AccountsService SetXSession/SetSession/SetSessionType with readback, inactive Openbox absence, native lock negative/positive authentication and natural shutdown/fsck passed. AMD single virtio-vga adapter fixes the blank dual-GPU recording; genuine 1920x1080 Settings/lock PNG ZIP docs/screenshots/build020-wayland-amd64-settings-lock.zip preserves originals/hashes. Product default routing/persistence and candidate-kernel Wayland are separate, still open.

Separate Secure Boot component prototype uses the unchanged qualified9898bab7 ISO from frozen176372a source, authenticated pinned signed Debian shim/gcd/MokManager, factory-enrolled private OVMF variables, actual SecureBoot/SetupMode/lockdown assertions and official unsigned Debian kernel rejection. No product/kernel/firmware change or keys enrolled. Three local input/boundary tests plus three Wayland tests passed; runtime workflow not yet dispatched/passed. Reports only; no signed installed chain, production, physical or release qualification inferred. EFI49118594819 remains active; do not duplicate. Android off, $0, RC1 incomplete, binaries withheld.

## Native Wayland functional PASS; visual/default integration remains open

3510e2c/run49115339173 PASSED AMD64/job151084233815 and ARM64/job151084234114 actual native GDM negative/positive password login, logind user Type=wayland/current-PID GNOME startup, real Wayland socket/Settings accessible frame, native lock wrong-password rejection/correct unlock, natural shutdown/fsck. Observer Type=simple resolved startup blocking. Original reports/PNGs preserved; genuine ARM Settings/lock1920x1080 ZIP docs/screenshots/build020-wayland-arm64-settings-lock.zip includes hashes. No production default registration, candidate-kernel Wayland or physical hardware pass inferred.

AMD captures lack visible GNOME UI despite native functional checks; kernel reports default bochs VGA primary in addition to explicit VirtIO. Next fixture uses one AMD virtio-vga adapter with default VGA disabled, leaves ARM GPU unchanged, and adds actual ordinary-user AccountsService preference changes through native user scope before product routing changes. No root setters/permissive policy; inactive Openbox must stay stopped. Three targeted local regressions passed. Existing authenticated ARM/AMD Wayland results preserved; AMD visual and normal-user preference authorization remain unqualified until new results. EFI host-checker dependency fixed separately; image9898bab7 unchanged, no kernel/image replay. $0, Android off, RC1 incomplete.


## EFI native installation/boots passed; final host checker missing

977be3f/run49113128765/job151077270586 overall FAILED after actual native EFI installation, identical vendor/fallback PE validation, two installed UEFI boots, native PAM wrong/correct login/JR Lite desktop and cold-restart identity/preferences/user-file checks PASSED. Original reports/PNGs/host job log preserved. Last traceback is host FileNotFoundError fsck.fat, not an OS boot or authentication failure. Actual ESP/root final filesystem validation remains unqualified; do not label the overall job passed.

Fixture host lacked dosfstools although product/guest already contains it. Add host dependency, absolute /usr/sbin/fsck.fat and fail-fast executable check before fixture construction; four local fixture regressions passed. Source ISO9898bab7/kernel unchanged, no image/kernel replay. Original private target/check images were not retained/uploaded, so complete fresh native installation is necessary to obtain real final filesystem evidence; hashes cannot substitute. Wayland49115339173 remains active independently. No security/confirmation changes, Android off, $0, RC1 incomplete.


## Wayland observer failure preserved and repaired

977be3f/run49113144924 failed both ARM64/job151077313670 and AMD64/job151077313890. Originals/screenshots preserved. Guest native input device was registered; no authentication/Wayland pass inferred. New observer inherited Type=oneshot under graphical.target while waiting for greeter/session, and its output stayed in journald rather than serial artifacts. This prevented useful error evidence and coupled target completion to observer exit.

Fixture-only correction uses Type=simple, requires actual system graphical.target active, routes stdout/stderr to architecture serial TTY and records phase/probe failures without secrets. All native PAM wrong/correct login, real Wayland type/socket/current-PID startup, native Settings, lock negative/positive and fsck requirements retained; no deadline increase, policy/kernel change or default-product routing claim. Three structural regressions pass; actual retry required. EFI49113128765 remains running independently. Preserve current ARM image49088339109 and qualified x86 image9898bab7; no image/kernel repeats. $0, Android off, RC1 incomplete.


## Trusted Secure Boot asset inventory — 2026-12-13

0f768dc/run49113520595/job151078505055 completed authenticated Debian snapshot download and PE/copyright inspection. Signed shim and Debian-signed GRUB/gcd assets and pre-enrolled OVMF test variables are available from trusted repositories; original metadata, paths, SHA256 and licenses preserved under hardware/build020-evidence/0f768dc-49113520595/secureboot-assets/. Unsigned monolithic assets are also present and correctly reported. sbverify --list can exit0 for an unsigned file; inspection exit status is NOT cryptographic verification or a Secure Boot pass.

Remaining: integrate/test a complete firmware-to-shim-to-GRUB-to-kernel chain, actual SecureBoot=1/SetupMode=0 and negative rejection checks, then signed installed fallback chain without NVRAM writes. No binary released or kernel signing-policy change. This x86 UEFI work does not establish Chromebook Depthcharge/vboot acceptance; board firmware policy after reset remains unknown. EFI49113128765 and Wayland49113144924 continue independently; no duplicate dispatch. $0, RC1 incomplete, Android off.


## Repaired EFI loader image qualified — 2026-12-13

4846286/run49111285029/job151071408042 PASSED exact whole-ISO repeat, ext4/FAT32 construction checks and all four BIOS/UEFI CD/virtual-USB boots, maintenance/isolation/hash checks and natural shutdown. Original reports preserved. New withheld ISO9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996; package/source inventory hashes unchanged. Four full-install checks repinned. Next actual firmware=uefi retry must verify native vendor+fallback loaders, installed boots/authentication/cold persistence/fsck; not passed by image-only tests.

Separate Wayland fixture is ready for native ARM64/AMD64 GDM login, actual user Wayland/Settings and native lock controls using guarded guest keyboard. Product default registration/persistence still open. Preserve successful current-source ARM image49088339109 and all earlier native BIOS/desktop tests; no unchanged ARM/kernel rebuild. RC1 incomplete, Android off, $0, binaries withheld.


## Native Wayland qualification fixture prepared — 2026-12-13

Confirmed product registration gap: build-rootfs diverts upstream X/Wayland entries and registers only the JR X11 selector. Do not claim default GNOME Wayland qualified. Before changing existing product/session routing, add separate ARM64/AMD64 fixture: unchanged product runtime, private GNOME Wayland entry, ordinary native GDM defaults with no autologin/Wayland-disable override, actual PAM negative/positive login, logind Type=wayland/current-PID GNOME protocol/socket checks, real native Settings accessible window and negative/positive native lock authentication, natural shutdown/fsck.

Guest-only uinput keyboard uses ordinary matching packaged module, requires marked QEMU before any device access and verifies exact virtual input device; passwords remain in memory and normal PAM dialogs. No privileged unlock, PAM/Polkit changes, kernel source/config changes or host input access. Private probe copies add Wayland display context and focused/enabled password readiness. Three structural regressions and generated shell syntax passed; no runtime pass yet. Product entry/default persistence and candidate-kernel/hardware Wayland remain separate gates. Existing EFI repaired-image49111285029 continues independently, no duplicate. $0, Android off, RC1 incomplete.


## Overnight ARM PASS; confirmed EFI loader repair — 2026-12-13

ARM d239436/run49088339109/job150998925856 PASSED current-source payload identity, unchanged kernel/config/systemd guards, actual same-build Lite and GNOME/security/fsck, clean board FIT/GPT composition, exact isolated DT and tested-kernel extraction, IMG/BIN byte identity. Originals preserved. Withheld ARM IMG/BIN SHA570faf5094576faafb4367a324b7a244eb3cb1a30a4d245c7af5747b3b0de5fb; FIT50207b3214c943e4a0ae32d6bd317c842774c9cdbf05c7176d68ba0bdacb9e5d; isolated DT unchanged3d9482a3. Generic ARM QEMU and offline board composition are not physical boot, firmware acceptance, Recovery Utility writing or native board-installer qualification. Android ARM remains unresolved.

EFI29842fc/run49087426741/job150996081616 FAILED after actual EFI-mode source startup and native installation advanced. Exact native traceback: Calamares fallback-copy expected /boot/efi/EFI/debian/grubx64.efi, absent because our wrapper appended --removable (GRUB created only fallback). Repair retains --no-nvram, lets native GRUB create vendor loader and native Calamares perform configured fallback copy. Keep installEFIFallback=true; strengthen installed ESP checks to require byte-identical PE vendor/fallback loaders. No authentication/storage/signing policy relaxation. Five profile and four full-fixture local regressions passed. Changed image needs new checksum/repeat/boot qualification before full EFI retry; oldc599 pin is not valid for changed wrapper. Do not repeat ARM kernel/unchanged gates. $0, RC1 incomplete, Android off, physical binaries withheld.


## Current-source Obiwan qualification prepared — 2026-12-13

Primary ARM target: existing clean research composition uses frozen6217e5b. Add separate current-source workflow, preserving original frozen workflow/manifest and all earlier evidence. Require exact unchanged kernel source/config/tooling Git tree87a1bd1b215713b9c17499ca21a91cc525c3d8b4 before compilation; preserve exact four qualified config/reference/systemd binary hashes and compare every deployed JR Python runtime member to current checkout. A changed rootfs explicitly does NOT inherit historical runtime passes. Both real same-build Lite and GNOME/security/fsck are mandatory before clean FIT/GPT/IMG composition, with exact isolated DT and tested-kernel extraction guards, reports only.

No matching distributable kernel/module binaries/private signing key were retained from the earlier ephemeral job; hashes alone cannot compose a current image. Use existing compiler cache, same unchanged source/config and a fresh per-build private certificate, followed by actual runtime qualification. No private key upload/reuse, no source/kernel/DT/Android changes, no physical release or firmware acceptance claim. Two new structural regression tests plus original frozen-plan guard pass; ARM64/AMD64 Linux regression added before costly dispatch. Board-specific external installer and physical policy/writer/UFS/peripheral gates remain open. EFI49087426741 continues independently. $0, RC1 incomplete.


## Installed cold restart PASS; EFI installation active — 2026-12-13

828dd19/run49084482848/job150986681143 PASSED actual native disk installation and two authenticated JR Lite boots of the same virtual installed disk. Actual boot IDs differ, machine ID/account remain stable, Lite preference and user-owned sentinel persist. Native wrong-password rejection/correct login each boot, no autologin, natural poweroff and final ext4 fsck passed. This is cold power-cycle qualification; guest-initiated reboot is not claimed. Old ISO3ffcbcd9 evidence preserved separately.

EFI installation49087426741 active on exact29842fc after both architecture component49087136191 PASSED, using qualified new ISOc5997315. Do not duplicate or infer EFI/Secure Boot success. Current AGENTS shortened with full previous bytes archived/hash protected, retaining owner/deferred specifications. Primary Obiwan and all outstanding software/physical gates remain documented; RC1 incomplete, Android off, $0, binaries withheld.


## FAT32-ready image qualified; EFI native installation gate prepared

 c597ea2/run49085433125/job150989672955 PASSED real ext4/FAT32 regular-file preflights, exact whole-ISO repeat, all four BIOS/UEFI CD/virtual-USB boots, live maintenance/isolation/hash checks and natural shutdown. Original evidence preserved. New withheld ISO SHA256 c599731526f233610bf808907c98de6c516826da2ca5164b9c120c44cd76e834; package inventory68c19336ec882162fdbba53ed540c114fd5e269b2fec8046330cd263c5916153. Four full-install pins updated. Prior3ffcbcd9 evidence remains valid only for older product.

Next private workflow accepts explicit bios/uefi mode; UEFI uses only readonly OVMF code, native firmware detection, native GUI confirmation, GPT/ESP and removable EFI loader checks, two actual installed authenticated boots and read-only ext4/FAT32 fsck. No firmware-variable writes authorized or generic GRUB on Obiwan; invalid board modes fail before fixture creation. Four targeted fixture regressions/shell syntax passed. EFI installation and Secure Boot not passed yet. Cold restart49084482848 remains active on frozen828dd19, no duplicate. Product changes only dosfstools/prerequisite guards already qualified; no kernel/DT/Android code changes. Primary Obiwan and remaining RC1 gates remain open; $0, Android off, binaries withheld.


## Native EFI filesystem prerequisite qualified and integrated

Targeted a357aa8/run49084891441/job150987952480 PASSED actual matching KPMCore FAT32 support before/after signed dosfstools4.2-1.2: create/check false before, true after in main/worker threads, plus actual96MiB regular-file FAT32 format/read-only fsck. Required normal packaged D-Bus/Polkit services; earlier missing-socket diagnostic preserved as FAILED. No permissive policy. Actual ISO inventory confirmed dosfstools absent.

Integrate dosfstools into Calamares product/private fixture, require native mkfs.fat/fsck.fat before configuration, and extend real construction regular-file preflight to FAT32. Five profile and three full-fixture regressions initially passed; one of two fixture regressions initially failed because its required-dependency assertion still expected the old list. Updated it to require dosfstools as well; both fixture tests then PASSED. This changes the image: qualify new exact repeat/boot hash before repinning full-install. Do NOT dispatch new full-install using old3ffcbcd9 with changed product. Active cold-restart49084482848 remains valid on frozen828dd19 old product and must be left running. EFI installation/boot and Secure Boot remain unqualified. No ARM/DT/kernel/Android changes; primary Obiwan gates remain open; RC1 incomplete; $0.


## Installed cold-restart gate prepared

Preserve native installed authentication/desktop/fsck pass49081230098 and both-architecture component49080958257. New fixture boots the same installed disk twice with natural poweroff between, requiring actual PAM negative/positive login and JR desktop on both boots, different kernel boot IDs, stable machine/account identity, persisted Lite preference and user-owned sentinel. This is a cold power-cycle gate, not a guest-initiated systemctl reboot claim. Strict natural shutdown handling remains unchanged; capture allowlist adds only installer-restarted. Three local fixture regressions and shell syntax passed. Product image3ffcbcd9 unchanged; no image/kernel repeats. Next await existing Linux regressions then dispatch one full install/cold-restart workflow. RC1 remains incomplete, Android off, $0.


## Installed native password desktop PASS — 2026-12-13

fc20505/run49081230098/job150976504905 PASSED native installation, BIOS/GRUB boot from installed disk only, visible GDM target account, actual PAM wrong-password rejection and correct-password login, official JR selector, real JR Lite Xorg desktop, no simultaneous user GNOME, no autologin, natural shutdown and read-only filesystem integrity. Original reports/PNGs preserved; genuine installed first-setup/desktop screenshot047 in docs/screenshots/build020-dec13-installed-password-desktop.zip with hashes. Both architecture component suites49080958257 passed. Actual source image3ffcbcd9 unchanged.

Scope: private target Xorg/accessibility observer and explicitly selected official JR session, not production default Wayland/session or physical hardware. Next qualify restart/password-login/persisted desktop preference on the same installed disk, then EFI/recovery and remaining RC1 gates. Actual ISO inventory lacks dosfstools, an identified EFI filesystem prerequisite requiring targeted native qualification before EFI installation. Primary Obiwan board backend/firmware/Recovery Utility/physical and security/update/release gates remain open. No Android/kernel/firmware changes, Android off, binaries withheld, $0, RC1 incomplete.


## Installed visible greeter confirmed; input-tool fixture repair

301b81d/run49078162868/job150966876022 completed native installation and BIOS/GRUB/GDM/account checks, then FAILED at display-probe automation. Genuine installed PNG065 visibly shows GDM with JR Target Test. No password-authentication pass. Private fixture copied xdotool with copyfile (new file0644), losing execute permission. Narrow repair uses copy2, asserts executable bits and native chroot ldd dependencies before boot. Display-probe errors now reported once without passwords. No deadline/authentication/product/kernel change; ISO3ffcbcd9 unchanged. Three targeted local fixture regressions PASSED. Originals preserved. Continue actual password gate; preserve earlier full install/fsck pass49075815420; no boot image/kernel replay. RC1 incomplete, Android off, $0, physical gates remain.


## Next installed authentication gate prepared

Preserve first native install/BIOS-GDM/account/fsck pass49075815420. Fixture now attempts real visible greeter, native PAM wrong-password rejection, correct-password login, official JR selector and actual Lite desktop readiness. Private QEMU fw_cfg carries random source credential as root-only volatile data, never an installed password file or log/argument. Explicit JR session preference through AccountsService; Xorg and packaged greeter accessibility test fragment only in private target copy. This does not qualify production default Wayland/session selection. No PAM/Polkit/automatic-login or kernel changes. Three targeted fixture regressions and shell syntax pass. Product ISO3ffcbcd9 unchanged; do not repeat image/kernel tests. Dispatch full-install once after published source; preserve all results accurately.


## First actual native installation PASS — 2026-12-13

5dd3f8f/run49075815420/job150959473703 PASSED actual native GUI confirmation/disk installation, exact installed JR/kernel file identities, BIOS/GRUB boot from only installed disk, GDM/graphical.target service and password-account/no-autologin assertions, normal shutdown and read-only ext4 fsck. Source SquashFS769622016 bytes; actual installed used1831079936 bytes on16GiB target. This differs from historical2.49GB regular-file copy test. Private QA observer added after install; no disk binaries published. Original reports/PNGs preserved; actual Finish screenshot160 archived in docs/screenshots/build020-dec13-native-install-completed.zip with hashes/provenance.

Installed frames are black at the early service-ready observer; do NOT claim visible greeter or desktop authentication. Next gate: actual GDM UI readiness, negative/positive native password authentication, JR session, reboot/EFI/recovery. Primary Obiwan board-specific installer/latest image/firmware/Recovery Utility/physical qualification and remaining RC1 release/security/update gates remain open. Product ISO3ffcbcd9 unchanged. Android off; RC1 incomplete; $0; no Build021.


## Credential fixture qualified; actual retry active

Native actual-generator test5dd3f8f/run49075699317/job150959103829 PASSED100 distinct high-entropy mixed-class private credentials through matching snapshot cracklib; weak input still rejected and no policy/account changes. Original job log/provenance preserved. Full native installation **49075815420** IN PROGRESS on exact **5dd3f8f77d28e5b4e18eef3976829c32eaaad1c3**. Product image unchanged3ffcbcd91864d179aa135bb2573b20b8fface32e901dcdd9e6394c17169ded3a; no duplicate image/kernel qualification. Check sparsely, import completed JOB calamares-full-disk, diagnose only actual failures. No installation/installed boot/authentication pass inferred. $0, RC1 incomplete, Android off, physical binaries withheld, Build021 deferred.


## Native test credential rejection — 2026-12-13

Full retry49073828670/job150953216959 on d97e70f FAILED before installation at native Users Next. Actual PNG147 reports password too simplistic/systematic; weak-input rejection passed. No target installation/installed boot pass. Original evidence preserved. Fixture-only repair generates 192-bit random URL-safe input with mixed-class prefix/suffix instead of random hexadecimal alone, prechecks the actual private credential with native FascistCheck before UI, and uses existing native-auth typing pace80ms. No credentials logged, no public fixed password, no policy change. Three local fixture regressions pass. Cheap targeted actual-generator/native-dictionary workflow precedes full install; product ISO3ffcbcd9 unchanged, no image/kernel repeat needed.


## Cleanup-repaired image qualified — 2026-12-13

1e0b047/run49072603440/job150949396096 PASSED exact whole-ISO repeat and all four BIOS/UEFI CD/virtual-USB boots, live maintenance guards, sentinel/media preservation and natural shutdown. Original evidence imported. New withheld ISO SHA256 3ffcbcd91864d179aa135bb2573b20b8fface32e901dcdd9e6394c17169ded3a; package/source inventory hashes unchanged. Four full-install pins now use this exact source. Native cleanup separately passed actual APT removal/protected-state preservation49072077461. Next full-install retry only after verified push; no installed boot/authentication pass yet. RC1 incomplete; Obiwan installer/firmware/physical qualification remains separate; Android off; $0.


## Actual cleanup repair qualified — 2026-12-13

1e0b047/run49072077461/job150947730860 PASSED actual native APT removal/maintainer scripts after simulation. Only installed live-boot, live-boot-initramfs-tools, calamares and calamares-settings-debian removed; all protected versions/states and exact APT compatibility policy unchanged. Originals preserved under hardware/build020-evidence/1e0b047-49072077461/installer-cleanup/. Root cause proven by original diagnostic49071424120: absent live-config/live-config-systemd caused APT100. Five local profile regressions pass. Changed-image qualification dispatched on1e0b047; obtain new SHA before repinning/repeating actual full installation. No full installation/installed boot/authentication pass inferred. Primary Obiwan ARM installer and physical gates remain open. Android off; $0; RC1 incomplete.


## Native installer package cleanup diagnosis — 2026-12-13

Actual installation49069283764/job150938852200 on3482571 FAILED at the later native packages job. The original GUI error reports apt-get --purge -q -y remove live-boot live-config live-config-systemd live-tools calamares calamares-settings-debian exit100. Actual unpacking/ext4/confirmation and the previous bootloader-config stage advanced; this is not completed installation or installed boot qualification. Original reports and genuine PNG178 are preserved in hardware/build020-evidence/3482571-49069283764/calamares-full-disk/.

Targeted diagnostic49071424120 onad3afa2 reconstructs the matching package stage and simulates the exact native cleanup using unchanged APT policy. It avoids repeating QEMU/full ISO boot qualification; actual APT output is required before selecting a repair. Preserve already-qualified ISO761b9cba and prior ARM/software evidence. Installed password login, EFI/recovery, remaining release/security/update gates and primary Obiwan installer/firmware/physical gates remain open. RC1 incomplete; Android off; binaries withheld; $0.


## Offline-GRUB source image qualified — 2026-12-13

15d0cfc/run49067661025/job150933687564 PASSED actual full ISO byte-identical repeat, real ext4 tool preflight, all four BIOS/UEFI CD/virtual-USB boots, native live-maintenance gating, unchanged sentinel/media hashes and natural shutdown. Both architecture component suites49067640971 passed. Original reports/PNGs preserved under hardware/build020-evidence/15d0cfc-49067661025/live-media-x86/. Exact withheld ISO SHA761b9cba47ee80f0980bedcc5a097f190d6486bb5bec44dd07c75a94e985609d; package inventory hash remains2c7d5d3760a69ad6364255a1a9cfdc04f4f0e6d87fcb668443bf6fc8774e8317. Native offline hook is not yet installation-qualified; full-install workflow/generator/boot-check/regression now pin this source for the next actual attempt. Preserve older6a7fc507 image results separately, no duplicate image/kernel qualification.

Remaining primary gates: actual native completion/installed BIOS-GDM boot, real password login/JR desktop/reboot/EFI/recovery; manual upgrade and release/security/source inventories; Obiwan board-specific ARM installer, latest image identity and firmware/Recovery Utility/physical qualification. Read-only source comparison found kernel/overlay/build-rootfs scripts unchanged since6217e5b, with six conditional live-dispatch lines in shell.py plus an unused cache-audit helper differing in runtime-side source. That comparison is not latest ARM image or hardware qualification. Android remains off; no kernel/DT/Android code or physical changes; RC1 incomplete; $0.

## Native unpacking passed; offline GRUB hook repair — 2026-12-12

Existing 97ac3c8/run49051785004/job150882328483 completed FAILED. Actual matching-module loading/read-only SquashFS source mount, native authentication/confirmation, target ext4 creation/mount and unpacking advanced successfully. Later Debian13.0.13 bootloader-config helper attempted apt-get install grub-pc and failed; original PNG201 and source helper confirm it assumes a Debian live package pool. It also re-enables os-prober, inappropriate for this live isolation profile. Originals/PNG180 actual26% progress preserved under hardware/build020-evidence/97ac3c8-49051785004/; screenshots-only ZIP docs/screenshots/build020-dec12-native-unpack-progress.zip explicitly labels the failed scope. No installed boot/authentication pass.

Replace only the pool-specific process hook using an explicit first-priority /etc/calamares/modules descriptor and a real fail-closed offline GRUB input check. Preserve native grubcfg and bootloader jobs, existing protected package policy, native authentication/final confirmation and no-NVRAM wrapper. Check unique root-owned native Calamares target mount, staged GRUB tools/platform modules/probing guard and native grub-install --version. Create normal GRUB defaults only if missing; preserve existing defaults. Encrypted/LVM targets fail closed pending separate initramfs qualification, with no plaintext fallback. Ten targeted local profile/fixture regressions passed. Changed product image must pass repeat/four-way boot and yield a new hash before full-install repinning; current6a7fc507 hash remains qualified only for the older source. ARM kernel/DT/Android unchanged; primary Obiwan software/physical gates remain open. RC1 incomplete, Android off, binaries withheld, $0.

## Actual ext4 creation passed; direct-kernel SquashFS prerequisite repaired — 2026-12-12

Correct 4d0c7c5/run49049524984/job150874960402 FAILED later at native unpackfs. Real confirmation, /dev/vdb1 creation, actual ext4 format and r/w mount passed, demonstrating the e2fsprogs repair in the installer. Genuine PNG155 says SquashFS source filesystem is not supported by the current kernel; upstream Calamares3.3.14 checks /proc/filesystems before mounting. This private direct-kernel fixture had not loaded SquashFS, while the qualified live ISO boots from it. Matching packaged kernel modules are already copied by test-qemu.sh; kmod34.2-2 is present. Do not change kernel config or bypass filesystem checks.

Fixture-only parity repair explicitly requires ordinary modprobe loop/squashfs, a real /proc/filesystems entry and actual loop,ro,nodev,nosuid,noexec mount of the exact qualified source. Verify native findmnt type/flags and actual JR source file, then unmount before proceeding to destructive confirmation. QEMU/full-test/source-path guards apply first; no physical devices or security policy changes. Source kmod dependency now explicit, already present. Three full-fixture and two UI-fixture regressions passed locally; actual runtime pending. Product ISO stays 6a7fc507…82370a2, so no image/kernel replay. Original failure reports/PNGs imported under hardware/build020-evidence/4d0c7c5-49049524984/. One earlier stale dispatch49049457996 selected pre-push5afe407 and was cancelled only after verifying wrong commit; no qualification pass inferred. RC1 incomplete, Android off, binaries withheld, $0.

## Guarded ext4 installer image qualified — 2026-12-12

5afe407/run49047726593/job150869100818 PASSED actual ext4 regular-file format/read-only fsck, strict whole-ISO byte-identical repeat, all four BIOS/UEFI CD/virtual-USB boots, native live-maintenance conditions/inactive units, no swap/unrelated mounts, unchanged sentinel/media SHA, normal machine identity and natural shutdown. All four original logs contain JR_LIVE_FILESYSTEM_MAINTENANCE_GATED. Withheld ISO SHA256 6a7fc507dc44593f539914934b496fb18f19e555174f52beedb04b67482370a2. Originals/provenance preserved under hardware/build020-evidence/5afe407-49047726593/live-media-x86/. Both architecture component suites 49047722421 passed. Full-install workflow/generator/boot-check/regression now pin only this qualified source; actual installation retry is next, not yet passed.

Preserve earlier unguarded ext4 image qualification 6a24137/49046684489/job150865682335, SHA9f37b0a7552a164b59e3057efa94ba9ab4c6ffb03e6e955c92e443156c9ec033. Do not use it instead of the guarded input. Native before/after KPMCore proof 49046682256 remains valid. Source audit found legacy cron entries skip systemd; scrub udev rule only hides snapshots and does not execute maintenance. No extra speculative template/global masks adopted. Installed maintenance defaults preserved by marker removal. RC1 incomplete; actual installed boot/login/EFI/retry and other acceptance gates still open; Android off; physical binaries withheld; $0.

## Native ext4 capability proved; live-only maintenance gate — 2026-12-12

Actual compiled KPMCore/Polkit probe 6a24137/run49046682256/job150865673954 PASSED both main and worker-thread command/output/regex checks. Before installing e2fsprogs, actual ext4 create/check support was false; after signed installation both became true. Original before/after JSON and provenance preserved. This proves a required dependency repair; it is not an installation pass. Full 6a24137 changed-image run49046684489 remains active and is preserved, not cancelled.

Review of newly added e2fsprogs maintenance units found persistent all-filesystem scrubbing and boot snapshot cleanup. Add native ConditionPathExists=!/usr/share/jr-installer/live-mode drop-ins for e2scrub_all.timer/service and e2scrub_reap.service. Live boot qualification explicitly starts these units only after checking exact guard presence, requires ConditionResult=no and inactive units, and retains unrelated-disk/media SHA checks. The existing installer removes the live marker, so installed maintenance keeps package defaults; no global masking or weakened filesystem checks. Four staged-profile regressions and Bash syntax passed locally. These storage-isolation guards change the live image, so a separate affected repeat/four-way boot run is required before repinning full-install source. No unnecessary kernel/browser/session replay. RC1 incomplete, Android off, binaries withheld, $0.

**RC1 remains incomplete. Boot binaries are withheld; $0 spent.** This is the
current gate index. Chronological failures and original evidence remain in Git,
BUILD_LOG.md and hardware/build020-evidence/; old pending notes are not current
instructions.

Latest implementation: `cee9126`. Actual disk test
[49019269529](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49019269529)
confirmed a missing CrackLib dictionary, not an authentication bypass or timeout
problem. Genuine Users-page screenshot and serial are preserved. The repair
adds signed Debian cracklib-runtime/wamerican, native dictionary generation and
real weak/strong checker probes. Both architecture component suites passed
[49021534726](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49021534726).
Changed-image native weak/strong password probes, strict repeat/four-way boot, isolation and natural shutdown PASSED in
[49021551215](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49021551215).
The new qualified ISO hash is `e8b2c7ad75ad1b6aa269e4f933984e029b4df149cca4a9d68ac7c81d8dc5e1c7`; the full-install test is now repinned to it. Actual retry 7976bcd/49023135966 passed native weak rejection, strong acceptance and target summary, then failed before confirmation because the fixture expected Install now rather than the visible Install Now. Only this exact fixture label is corrected; two local regressions pass, runtime retry pending. Genuine validated-password/confirmation captures are in docs/screenshots/build020-dec12-password-validated.zip. No actual disk install or installed desktop pass is claimed.

Preserved milestones: actual native preflight/cancellation `6686291`;
Calamares-enabled ISO repeat/four-way boots `0c9145f`; frozen-product ARM
Lite/GNOME/security/FIT/GPT/IMG-BIN composition `9c80379`; prior authenticated
session/browser/store/account tests as scoped below. Do not rerun unaffected
gates.

## Software acceptance

| Gate | Evidence / remaining work |
| --- | --- |
| Four mandatory review fixes | Qualified Linux component/native GUI regressions; preserve tests and original evidence. |
| Genuine GNOME/Yaru and Openbox sessions | Four authenticated switching/locking jobs passed at b80f76a, run 48633083040. Latest App Center-only fixes do not change session/authentication code. |
| First-account setup, shared home, preferences and login | Both native account/reboot jobs passed at b80f76a, run 48633082859. Optional autologin/native lock tests previously passed, source-scoped. |
| App Center install/remove, authorization and ordinary close | Both architectures passed at 92e417e, run 48895635796. No resident store processes after close; native PackageKit exit and fsck required. |
| Firefox install/setup/default/launch/close/remove | Both architectures passed at 92e417e, run 48895629357; preserved original screenshots and provenance. |
| Browser choice across reboot | Firefox passed actual authenticated reboot on x86 and ARM at a38993f, run 48906637857. Chromium authenticated reboot passed both architectures at 5ff1616 (48977079574). |
| Chromium choice and application compatibility | x86 passed native install/setup/default/window/locking/remove/refresh/cleanup/fsck at d3c1752, run 48904913750. ARM complete native workflow passed at 6f6e60e (48908903704); authenticated reboot passed both architectures at 5ff1616 (48977079574). |
| Manual metadata refresh | Passed both architectures; this is not an actual package upgrade. |
| Actual package upgrade and protected compatibility families | Open: signed upgrade success, failure/recovery, manual-only behavior, and protected systemd/accessibility override integrity need actual upgrade tests. Pins/holds currently prevent incompatible changes; not a production security-update mechanism. |
| ARM rootfs reproducibility | Historical repeated archives/manifests passed. New 5ff1616 repeat run 48977054389 failed with identical packages and one changed generated C-local-metainfo.xb cache. Next pair at be960f1/48979319724 passed byte-identically (a45ef124…917f01) and native Lite boot. Earlier divergence remains unresolved; failure-only header audit did not execute on matching inputs. No cache mutation/removal adopted. ad60454/48984973348 repeated the same archive and Lite boot successfully. Locked-account-date normalization remains qualified. Separate actual ISO assembly repeat passed ad60454/48984973476. |
| Candidate kernel positive/negative security controls | Actual fresh-kernel Lite/GNOME/security/shutdown/fsck and visible GNOME passed at 9c80379, run 48985559929 against the explicitly frozen 6217e5b product. Original kernel/rootfs/FIT/DT identities retained. Latest-source integration and exact stock configuration remain unqualified. |
| Actual full-size installation regression | Passed at 6217e5b, run 48903291452: actual 2,485,125,120-byte GUI cancellation/retry/copy, SHA-256 dda21d6ab91c6a4143e5ba48c195a573cd49a86941145915abb7644ea58a69f7 before installed boot, reboot/security replay and fsck. **This writes a regular image file, not a target disk.** |
| Physical-target installer implementation | Actual frontend/native authentication/disposable target preflight/cancellation/unchanged full 16 GiB target/shutdown/fsck passed 6686291/49014383842. Actual installation attempt 4d577da/49019269529 failed before confirmation because the password dictionary was missing. Narrow dependency repair cee9126 passed both architecture component suites (49021534726); changed-image qualification 49021551215 passed. Actual install retry is next. Actual disk install/installed boot/recovery and ARM board-specific backend remain open. Preserve the separate image-file copier. |
| Live desktop memory | Latest short post-auth TCG samples at 2bbc63a: x86 102260–102264 KiB / ARM 100188–100192 KiB; separate desktop CPU 1.564% / 2.447% of one core. Earlier x86 samples exceeded 100 MiB; reliable after-use bound remains unqualified. Display/other processes/system RAM are separately recorded in docs/build020-performance.md. |
| CPU/startup/responsiveness/stability | Existing scoped samples and restart/shutdown tests retained. Final live-media/account/installer changes require their own measured readiness, CPU/memory and stability results. |
| Candidate GNOME visual readiness | PASSED for frozen 6217e5b product/new actual kernel at 9c80379/48985559929: native current-PID startup marker and genuine visible 1920x1080 JR GNOME Shell/Mutter frame 045, security/shutdown/fsck. Earlier black captures remain preserved. This does not qualify every Settings/application window, all latest product integration, steady-idle performance or hardware. |
| Boot splash and genuine captures | Desktop/installer captures at 1366×768 and 1920×1080 preserved. Early candidate display/Plymouth remains unqualified. Native GDM is not itself the JR desktop. |
| Android | Prior x86 functionality preserved, runtime unchanged and disabled at startup. ARM framework/SurfaceFlinger/crosvm/KVM/Mali unresolved; documented limitation, not a new pass. |
| Production security/update review | Open: supported kernel/custom compatibility component update strategy, pinned-family vulnerability maintenance, stock-vs-candidate differences and release review. Virtual security controls do not establish production qualification. |
| License/source and release checksums | Existing attribution/source pins retained. New image packages require exact inventory, source/license coverage, image checksums and retained build provenance. No fabricated checksum for an absent/unqualified deliverable. |

## Requested installer deliverables

| Artifact | Current status / next qualification |
| --- | --- |
| `JR-OS-LiTE-x86_64.iso` | Base profile passed ad60454/48984973476. Calamares profile passed exact repeat/all four BIOS/UEFI CD/virtual-USB boots and normal identity generation at 0c9145f/49011406402 (fc7357ec…ba2005). Password-dictionary image repair passed native checker probes, exact repeat and all four boots at cee9126/49021551215 (e8b2c7ad…dc5e1c7). Full disk installation and signed Secure Boot remain open; no binary released. |
| `JR-OS-LiTE-Obiwan-ARM64.img` | Frozen 6217e5b clean research composition, actual same-build Lite/GNOME/security/fsck, unchanged isolated DT/FIT-contained kernel and IMG/BIN byte identity passed 9c80379/48985559929. Binaries withheld. Latest-source/live installer integration, firmware acceptance, physical UFS/peripherals and actual Recovery Utility writing remain open. |

Both finished products must offer genuine graphical Try and Install paths. The existing image-file copier remains distinct from the opt-in native Calamares frontend. The native graphical Try/Install route passed preflight; no label or successful preflight implies full installation qualification. Boot binaries remain withheld.

## Physical and firmware gates

- Exact target: Obiwan Rev 3 / Skywalker, MT8189 ARM64, SKU `0x20003`,
  FW_CONFIG `0x42400000`. Preserve keyboard and RT5682S/RT1019P overlays.
- Keep internal UFS controller `112b0000.ufshci` disabled in the final DT.
  Offline DT checks passed previously; a physical ancestry/isolation test is
  still required. `/dev/sda` is not a stable identifier for exclusion.
- Current firmware permissions/key policy remain unknown after reset. No
  permission changes, firmware flashing or developer-mode transitions are
  authorized here. If existing policy rejects the research key/external boot,
  this is a blocker, not permission to bypass it.
- Physical display, keyboard/touchpad, USB, Wi-Fi, Bluetooth, audio, Mali,
  battery, thermal protection, suspend/resume and external-boot recovery need
  actual target evidence. Direct-kernel QEMU does not exercise FIT/Depthcharge.
- Standard-PC BIOS/UEFI and raw USB-image boot can be tested virtually. Real
  USB-controller behavior and physical Secure Boot acceptance remain separate.
- Do not release binaries until all applicable software/security/media gates
  pass. A successful assembly or ISO checksum alone cannot authorize release.

## Recovery Utility and flashing compatibility

Chromium documentation describes Recovery Utility's **Use local image** flow
with a `.bin` image. It does not certify this project's `.img`, signing policy,
or hardware. See [Chromium's documented local-image writing flow](https://www.chromium.org/chromium-os/developer-library/getting-started/setup-chromebook/).

Offline GPT/FIT integrity and byte-identical `.bin` packaging can be checked
without writing a disk, but cannot qualify the actual Recovery Utility writer.
Final validation needs the supported utility on an authorized machine and an
explicitly approved disposable external USB drive, readback SHA-256 verification,
and permitted external boot on the target. Recovery Utility writing support,
firmware acceptance and **ChromeOS recovery installation** are distinct. Never
use ChromeOS recovery installation to install JR OS to internal UFS.

Standard flashing for the ISO means raw byte writing of the qualified hybrid
ISO, not copying the ISO file onto a filesystem. BIOS/UEFI virtual USB tests
must boot those exact bytes with no direct `-kernel` shortcut. Physical writing
still requires explicit destination approval. No physical write is performed
by the development scripts in this pass.
