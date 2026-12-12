# Build 020 RC1 acceptance and installer formats

Latest checkpoint: Firefox authenticated reboot passed both architectures (48906637857). Chromium x86 passed at d3c1752 and ARM full workflow passed at 6f6e60e (48908903704). Chromium reboot remains open. ISO bb7be70 passed four early GDM/media boots, but a38993f and ead930a failed target readiness: native GIS is visible while Plymouth wait blocks graphical.target. Native Shell-event handoff at 9fe9827 failed qualification; expanded read-only collector pending. Strict ISO repeat remains unqualified. Final current-payload kernel/large-copy replay passed at 6217e5b (48903291452), but subsequent clean-image composition failed an omitted reference-overlay path. Calamares is opt-in staged source, not a qualified disk installer.

This is the current gate index; continuity documents also retain historical
failures and pending checkpoints. Baseline: `1bb58be`. RC1 is incomplete. $0.

## Software acceptance

| Gate | Evidence / remaining work |
| --- | --- |
| Four mandatory review fixes | Qualified Linux component/native GUI regressions; preserve tests and original evidence. |
| Genuine GNOME/Yaru and Openbox sessions | Four authenticated switching/locking jobs passed at b80f76a, run 48633083040. Latest App Center-only fixes do not change session/authentication code. |
| First-account setup, shared home, preferences and login | Both native account/reboot jobs passed at b80f76a, run 48633082859. Optional autologin/native lock tests previously passed, source-scoped. |
| App Center install/remove, authorization and ordinary close | Both architectures passed at 92e417e, run 48895635796. No resident store processes after close; native PackageKit exit and fsck required. |
| Firefox install/setup/default/launch/close/remove | Both architectures passed at 92e417e, run 48895629357; preserved original screenshots and provenance. |
| Browser choice across reboot | Firefox passed actual authenticated reboot on x86 and ARM at a38993f, run 48906637857. Chromium reboot remains open. |
| Chromium choice and application compatibility | x86 passed native install/setup/default/window/locking/remove/refresh/cleanup/fsck at d3c1752, run 48904913750. ARM complete native workflow passed at 6f6e60e (48908903704); reboot persistence remains open. |
| Manual metadata refresh | Passed both architectures; this is not an actual package upgrade. |
| Actual package upgrade and protected compatibility families | Open: signed upgrade success, failure/recovery, manual-only behavior, and protected systemd/accessibility override integrity need actual upgrade tests. Pins/holds currently prevent incompatible changes; not a production security-update mechanism. |
| ARM rootfs reproducibility | Repeated archive/manifests and native desktop boot passed. Narrow locked-account-date normalization is qualified, not a universal reproducibility claim. Added live-media kernel/initramfs/squashfs path is a new, separate build. |
| Candidate kernel positive/negative security controls | Passed unchanged-kernel/current-payload boot at b80f76a, run 48633601836. Later package guard/observer product changes need final integrated payload replay before image release. Exact stock configuration is unavailable. |
| Actual full-size installation regression | b80f76a run 48633601836 passed the actual large-image copy/boot workflow. **This writes a new regular image file, not an installation disk.** It does not qualify a PC or Chromebook disk installer. |
| Physical-target installer implementation | Missing: authenticated privileged writer, explicit reviewed target/confirmation, capacity/integrity checks, mounted-disk/ancestry/boot-media rejection, cancellation boundaries and recovery, disposable-disk installation/firmware boot tests. Preserve the safe existing image-file copier. |
| Live desktop memory | After native authorization, short QEMU desktop RSS is about 102704–102708 KiB x86 and 100020 KiB ARM at b80f76a. Cross-platform after-use below-100-MiB target remains open. RSS excludes display server/system services; these are not physical steady-idle benchmarks. |
| CPU/startup/responsiveness/stability | Existing scoped samples and restart/shutdown tests retained. Final live-media/account/installer changes require their own measured readiness, CPU/memory and stability results. |
| Boot splash and genuine captures | Desktop/installer captures at 1366×768 and 1920×1080 preserved. Early candidate display/Plymouth remains unqualified. Native GDM is not itself the JR desktop. |
| Android | Prior x86 functionality preserved, runtime unchanged and disabled at startup. ARM framework/SurfaceFlinger/crosvm/KVM/Mali unresolved; documented limitation, not a new pass. |
| Production security/update review | Open: supported kernel/custom compatibility component update strategy, pinned-family vulnerability maintenance, stock-vs-candidate differences and release review. Virtual security controls do not establish production qualification. |
| License/source and release checksums | Existing attribution/source pins retained. New image packages require exact inventory, source/license coverage, image checksums and retained build provenance. No fabricated checksum for an absent/unqualified deliverable. |

## Requested installer deliverables

| Artifact | Current status / next qualification |
| --- | --- |
| `JR-OS-LiTE-x86_64.iso` | New real live-media assembler and BIOS/UEFI CD/USB boot tests under `release/`. Candidate only; not yet a qualified disk installer or signed Secure Boot chain. No download released. |
| `JR-OS-LiTE-Obiwan-ARM64.img` | Existing `kernel/compose.sh` creates a developer-key-signed research FIT/GPT candidate from an old rootfs path. It is **not** the final current live installer. Final current-rootfs composition, USB/storage drivers, RAM-backed live mode, native install/recovery, firmware acceptance and physical qualification remain open. Do not rename the old candidate to imply completion. |

Both finished products must offer genuine graphical Try and Install paths. The
existing Try/Install window deliberately describes virtual image creation; no
new menu label may imply that a disk installer is implemented. The initial ISO
experiment exposes Try only until an actual installer is qualified.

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
