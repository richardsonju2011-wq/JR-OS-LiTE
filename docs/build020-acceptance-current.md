# Build 020 RC1 acceptance — current gate index

## EFI and ARM passes preserved; two failures isolated

Latest five checked runs all COMPLETED; no old jobs remain active. EFI49121762276/job151104471639 on a84743f PASSED actual native EFI installation, matching vendor/fallback loader checks, two installed wrong/correct-password JR Lite boots with distinct boot IDs/persisted identity/home/preferences, natural shutdown and final read-only ext4/FAT32 fsck. Exact frozen176372a/ISO9898bab7 only, not new installed/default Wayland or Secure Boot. Original result JSON/PNGs/logs/checksums imported. Do not repeat this pass unless affected.

ARM reproducibility/desktop49121243528/job151102819628 (f8e7c91) and49121680811/job151104202104 (a84743f) PASSED; originals imported. Latest rootfs SHA256 fd85d66abf1d5fae8f33e57d74dc7530c45e9d45747e578785a9aabb0da0ce1a. These are packaged-kernel QEMU Lite/repeated-rootfs passes, not new board IMG, Wayland switching, Android ARM or physical evidence.

SecureBoot49121767336/job151104487837 FAILED before boot: GPT partitions1/2 overlap80 blocks when replay preceded replacing EFI/FAT data. xorriso documents replay AFTER file mappings. Move replay after all maps for positive/negative prototype; add order regression. No partition validation/signature check removed. Runtime remains unqualified.

Wayland49121473796 FAILED ARM64/job151103543638 and AMD64/job151103543910 after native login, product own-user preferences and native negative/positive lock tests passed. After first logout, actual screenshot shows native GDM username screen; accessibility registry activation times out and observer children trap in GLib. Existing widget helper discarded stderr, so 'native GDM after logout' timeout alone did not prove GDM absent. Preserve all originals; add bounded/deduplicated failed-widget stderr, actual new-greeter context and registry/compositor journal diagnostics before any production lifecycle repair. This is diagnostic instrumentation, NOT a claimed root-cause fix. No deadline increase/auth bypass/root session setters or assertion weakening.

Four Secure Boot fixture tests and three Wayland fixture tests PASSED locally. Next publish, require Linux component gate, dispatch at most one secureboot-live020 and one wayland020; no EFI/ARM repeat. Stop when CI waiting is the only work. Owner authorizes separate x86 ISO release after ALL applicable x86 gates pass, without waiting for unrelated ARM physical gates; this does not waive installed/default Wayland, signed live/installed chain, recovery/update/source/license/performance or final identity requirements. No ISO release yet; no Build021, $0, Android off, Chromebook physical protections unchanged.

RC1 is **incomplete**. Boot binaries remain withheld; expenditure is **$0**.
This index supersedes chronological pending notes. Original evidence is retained
under `hardware/build020-evidence/` and in Git. The previous index is preserved
byte-for-byte in [acceptance-through-a84743f.md](continuity/acceptance-through-a84743f.md),
SHA-256 `fa4f1ea6d157397d0fa8dbd8e180ddb50de8629168001f64d9ebc18112b871ed`.

## Source and image identity

Current implementation `f8e7c91` adds real GDM Wayland registration and own-user
session preference routing. `a84743f` repairs isolated test observation and
signed-boot package staging. Neither change modifies the kernel, overlay source,
Android runtime, firmware or physical disks. The changed runtime does **not**
inherit earlier image/desktop passes. Targeted tests precede image recomposition.

| Artifact | Last verified exact scope | Release status |
| --- | --- | --- |
| `JR-OS-LiTE-x86_64.iso` | `4846286`, run [49111285029](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49111285029): whole-ISO byte-identical repeat, real ext4/FAT32 preflight, BIOS/UEFI CD and virtual USB boots, live isolation/identity/maintenance guards, natural shutdown. SHA-256 `9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996`. | Prior-source candidate only; unsigned chain; not latest Wayland payload. Withheld. |
| `JR-OS-LiTE-Obiwan-ARM64.img` | `d239436`, run [49088339109](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49088339109): same-build real candidate-kernel Lite/GNOME/security/fsck; exact deployed Python payload; isolated DT, FIT/GPT and extracted kernel checks; IMG/BIN identity. SHA-256 `570faf5094576faafb4367a324b7a244eb3cb1a30a4d245c7af5747b3b0de5fb`. | Prior-source research image; no board installer/firmware/physical pass. Withheld. |

The ARM FIT SHA-256 is `50207b3214c943e4a0ae32d6bd317c842774c9cdbf05c7176d68ba0bdacb9e5d`;
isolated DT SHA-256 is `3d9482a3746048cead7d522146c6c2f8c5aa2bbf404ae70fab268aa08d4471af`.
Hashes identify bytes; they do not establish bootability or firmware acceptance.

## Software acceptance gates

| Gate | Qualified evidence and exact remaining work |
| --- | --- |
| Mandatory review fixes | Independent appearance validation, PNG limits, hard-link preflight and GUI/headless volatile parity retain successful Linux regressions. Both architecture component runs `49120486768`, `49120658854`, `49121243515`, `49121680873` passed. |
| Native GNOME Wayland login/locking | Both architectures passed `3510e2c/49115339173`, then `ed5040a/49118608273`: native GDM wrong/correct password, Wayland logind/socket, real Settings, native lock wrong/correct password, natural shutdown/fsck. Latter also passes ordinary-user AccountsService authorization/readback. AMD single-GPU repair produces genuine visible Settings/lock PNGs. Packaged VM kernel; not candidate-kernel/Obiwan qualification. |
| Product Wayland/default routing | New product entry `jr-wayland`, first-account fallback `jr-os-lite`, native preference persistence and four authenticated exclusive GNOME↔Lite transitions are under targeted qualification on `f8e7c91`. Fresh default first-account/live/installed route still needs qualification; no pass from the isolated earlier entry. |
| Native BIOS disk installation | `5dd3f8f/49075815420` actual final Install Now→Finish installation passed. `fc20505/49081230098` installed native password/JR Lite/fsck passed. `828dd19/49084482848` two real installed cold boots, distinct boot IDs, native negative/positive authentication, stable identity/shared file/preferences, natural poweroff/fsck passed. Source-scoped prior images. |
| Native EFI disk installation | `977be3f/49113128765` actual installation/vendor+fallback loader checks and two authenticated installed UEFI boots passed, final host checker failed missing `fsck.fat`; overall failure retained. `ed5040a/49118594819` later failed read-only AT-SPI timeout before completion; no install pass. `a84743f` retry retains40-second read observer and900-second overall completion bound, prunes hidden Qt pages, retries only read timeouts while installer exists. Exact frozen ISO9898bab7, not latest product. Final FAT/ext4 checks subsequently PASSED in a84743f/49121762276 with actual install/two authenticated EFI boots; frozen prior payload, not installed/default Wayland or Secure Boot. |
| Installer confirmation and recovery | Native weak-password rejection, administrator authentication, explicit final target/Install Now confirmation and pre-write cancellation passed previously. Actual interrupted native disk installation/recovery/retry remains open. The separate actual2,485,125,120-byte file-copier cancel/retry/hash/boot/reboot/fsck pass `6217e5b/48903291452` is not native disk installation. |
| Guest-initiated restart | Open. Two installed cold boots do not substitute for guest `systemctl reboot` qualification. |
| x86 Secure Boot | Signed Debian asset inventory passed `0f768dc/49113520595`; inspection listing alone is not chain verification. Isolated prototype `99ad73a/49120796395` failed missing signed MokManager dependency before boot. Explicit helper/common package repair under test. Require actual SecureBoot=1/SetupMode=0/lockdown, signed live CD/USB chain and native unsigned-kernel rejection, then complete signed installed chain. No keys enrolled/protections disabled. Not ChromiumOS vboot acceptance. |
| First-account/setup/preferences | Historical authenticated native account/reboot passes `b80f76a/48633082859`; new native session preference integration changes this scope and needs current setup/default-path testing. Password provisioning and authorization remain native. |
| Store/browser functionality | Preserve both-architecture store `92e417e/48895635796`, Firefox `92e417e/48895629357`, Firefox reboot `a38993f/48906637857`, Chromium reboot `5ff1616/48977079574`, and scoped native locking/transaction cleanup evidence. Rerun only changed integration paths. |
| Manual updates | Metadata refresh passed; actual signed package upgrade, failure/recovery and protected systemd/accessibility-family integrity remain open. Pins/holds are not a complete production security-update mechanism. |
| Reproducibility/source/licenses | Earlier strict ISO repeats passed. Historical AppStream cache divergence `5ff1616/48977054389` remains unresolved despite later matching repeats; no cache deletion/normalization adopted. Final current-source rootfs/image identity and complete distributable license/corresponding-source inventory remain open. |
| Performance/stability | Prior short post-auth TCG Lite samples: x86 `102260–102264KiB`, ARM `100188–100192KiB`; no universal after-use<100MiB claim. Separate desktop/display/system/Android measurements, steady idle/startup, extended stability and new session-routing tests remain required. TCG is not Chromebook performance. |
| Android on demand | Preserve existing actual x86 runtime/control evidence and off-at-startup policy; no Android code changed. ARM64 Android, SurfaceFlinger, crosvm/KVM and MT8189 Mali acceleration remain unresolved. Neither ARM desktop boot nor a launcher screenshot proves Android boot. |

## Primary Obiwan requirements

Target: Google Obiwan Rev3/Skywalker, MT8189 ARM64, SKU `0x20003`,
FW_CONFIG `0x42400000`. Preserve standard keyboard/RT5682S/RT1019P overlays.
Internal UFS controller `112b0000.ufshci` (`ufshcd-mtk`) must stay disabled in
final DT and inaccessible in live use. `/dev/sda` is not a stable exclusion rule.

- Implement and qualify a board-specific native external-storage installer.
  Generic PC GRUB is not a Depthcharge installer; internal UFS is never a target.
- After session integration passes, compose/test the current payload with exact
  unchanged qualified kernel/config/systemd/isolated-DT guards. Prior source
  passes cannot qualify changed rootfs. No unnecessary kernel/source rebuild.
- Current external-boot/key policy after reset remains unknown. Owner's read-only
  boot-screen state question is pending. No `crossystem`/flashrom probing, key
  enrollment, developer-mode transitions or security-setting changes authorized.
- Physical display/input/USB/network/Bluetooth/audio/GPU/battery/thermal/suspend,
  UFS isolation and external-boot recovery require actual target evidence.
  Direct-kernel QEMU does not exercise Depthcharge/FIT firmware acceptance.
- Do not release a physical boot binary or claim Stable/production readiness
  before all applicable safety, software, firmware and hardware gates pass.

## Media writing and Recovery Utility

Both final formats need genuine graphical Try and Install paths, explicit
installation confirmation, live internal-storage isolation and final checksums.
The actual native PC frontend is distinct from the existing image-file copier.

Recovery Utility's documented **Use local image** `.bin` flow does not certify
JR's IMG, firmware signing policy or ChromeOS recovery installation. Offline
IMG/BIN identity passed; actual authorized external-USB write/readback and target
boot remain untested. Never use ChromeOS recovery installation to install JR to
internal UFS. See [installation/recovery instructions](build020-installation-and-recovery.md)
and [Chromium's local-image writing documentation](https://www.chromium.org/chromium-os/developer-library/getting-started/setup-chromebook/).

Standard ISO flashing means writing the exact qualified hybrid ISO bytes, not
copying the ISO file onto a filesystem. Virtual raw USB boots passed for the
prior exact ISO. Physical writing requires explicit destination approval; none
has been performed. Withheld binaries are not available as public downloads.

Build021/IconKit/Wallpaper Engine remains deferred until RC1 software acceptance.
