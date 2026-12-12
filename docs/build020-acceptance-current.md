# Build 020 RC1 acceptance and installer formats

1c312ce Calamares ISO run49009813803/job150745972256 FAILED strict repeat; original staged hashes prove exactly two regular-file differences: /var/cache/ldconfig/aux-cache and /var/lib/dbus/machine-id. AppStream caches, runtime /etc/ld.so.cache, packages and the other three payload components matched. Native package installation regenerated the image identity and inode-dependent auxiliary build cache. Narrow repair restores the existing generic-image convention: validated empty regular /etc/machine-id plus /var/lib/dbus/machine-id symlink to it after all package installation. It rejects unexpected symlinks, parents, contents and hard-linked system IDs before mutation. Builder auxiliary cache stays intact and only that exact member is omitted from SquashFS; runtime linker cache, AppStream, services and security policies are unchanged. New boot assertion requires initialized nonzero machine ID and matching D-Bus identity without logging it. Three actual POSIX file/link regressions are explicitly skipped on Windows, pending Linux CI; no local pass claimed. Bash validation pending. Original full ISO cmp and all four boot/isolation/deadline gates retained. Native virtual-device preflight passed and its full frontend/partition/cancel/hash job remains active, not restarted. RC1 incomplete; boot binaries withheld; Android off; $0.

Fresh ARM kernel 9c80379/run48985559929/job150668100056 PASSED both real Lite/GNOME boots, unchanged positive/negative signature/LoadPin/mount checks, natural shutdown/fsck, native current-UID/PID/boot/start-time Shell readiness, clean FIT/GPT composition, exact isolated DT and tested-kernel/FIT identity, and byte-identical IMG/BIN copy within the build container. Genuine GNOME frame boot-045.png now visibly renders the JR-branded Shell/Mutter desktop at 1920x1080; earlier black frames are preserved, not reclassified. Image/BIN hash 06b17915103882ab3a9805b65d17138487bba8d08dad57cc0897ed67300e282b; tested Image c594c41e758d0ef1be5065a25d7335680dddade30850ab1467b4c7bdccc368a3. This is the explicitly frozen 6217e5b product, not blanket latest-source integration. No further kernel rebuild is needed for these passed gates. Private keys/binaries remain withheld; firmware/physical/Recovery Utility writer gates remain false. Original artifacts and new genuine GNOME screenshot ZIP preserved.

4a05afd native preflight 48986855747/job150672212053 FAILED before VM boot: modern QEMU rejected serial on the raw drive backend. Corrected only the fixture to if=none plus a named virtio-blk-pci device serial, with an actual paused-device/qtree preflight before building the OS. Original Try/Install/authentication/accessibility/cancellation/target-hash assertions and deadlines remain unchanged. Two generated-fixture tests and Bash syntax passed. Calamares-enabled ISO 48986955603/job150672528288 FAILED strict repeat: kernel/initrd/GRUB config matched, SquashFS differed; resulting payload-derived GPT GUID difference is expected, not the previous mastering clock defect. No new boots ran. A bounded-memory native per-file SHA inventory is now captured for each staged root to locate the differing payload without blind cache deletion or relaxed cmp. Both affected targeted qualifications remain pending. A prior evidence import was blocked by automatic review-service usage quota, not an unsafe-action ruling; it did not execute or get bypassed. It succeeded normally after owner resume. RC1 incomplete; Android off; $0.

Actual x86 live media ad60454/run48984973476/job150666233143 PASSED the lightweight genuine GRUB mastering repeat, complete OS ISO byte-identical repeat, all four BIOS/UEFI optical/virtual-USB boots, active graphical.target/native GDM, overlay root/no swap/no unrelated mounts, unchanged sentinel and ISO hashes, natural shutdown. Withheld ISO SHA256 2e6d642de680ce8853ecf288dcaf4c764885a9d84fbe645a7e768e604f46cf11. Original reports/PNGs/provenance preserved. This profile excludes Calamares and does not qualify disk installation, Secure Boot, a completed JR desktop login or physical hardware. ARM rootfs ad60454/48984973348 also passed strict repeat (unchanged a45ef12479f3b4aac5442db941a39e34cfa8d3a5026d750be890cf9930917f01) and actual Lite boot/shutdown; earlier cache divergence remains unresolved, not fixed by this matching pair.

Actual frontend 6d886de/run48985738959/job150668679754 failed the original Try-return assertion. Genuine PNG shows Try has keyboard focus but remains open after Return; standard Linux ttk button activation uses Space. Correct fixture uses normal Tab/Space while retaining actual return-to-desktop/no-installer and all native auth/cancel assertions, with no product change or relaxed deadline. New opt-in disposable 16 GiB regular-file QEMU target extends qualification through capacity/location/keyboard/partition pages, then cancels without erasing/installing; its entire before/after SHA256 must match. It explicitly checks named virtual serial, size, blank signature, no target mounts and live-root identity. This is not full disk installation. Two actual fixture-construction regressions pass after correcting a local insertion-boundary assertion caught before publication. Actual combined runtime pending. Heavy GUI workflow is now manual-only to avoid duplicate builds. RC1 incomplete; Android off; binaries withheld; $0.

Native Calamares 7c2f33f/run48984379059/job150664352063 PASSED actual unchanged wrong-password denial, correct stock pkexec/PAM/Polkit authorization, accessible JR welcome and native cancellation, followed by natural shutdown/fsck. Signed Debian dbus-x11 was the added fixture dependency; AT_SPI_BUS was already present. Original PNGs/logs/package/hash provenance preserved. Adopt only this precompiled dependency in the opt-in live installer stage, with an early missing-helper configuration guard and regression. No root bus environment injection, policy/X access change or unnecessary X11 advertisement product hook. Capacity correctly blocked the undersized/no-target fixture; disk installation itself remains unqualified. Local default-sandbox profile tests hit Windows strict-path PermissionError, not a product failure/pass; repeat authorized checks separately.

Fresh-kernel c67bcf7/run48981363949/job150654773919 PASSED all five exact non-kernel identity guards, actual same-build signed-module acceptance/unsigned rejection/LoadPin denial/ordinary mount controls/Lite boot/shutdown/fsck, clean-rootfs composition, exact isolated-DT identity and FIT-extracted tested-kernel identity. New Image SHA256 52bc9466533a66a2069c1f07f570a072ba3bcc501bd81e41c04d136ce587ef35; isolated DT 3d9482a3746048cead7d522146c6c2f8c5aa2bbf404ae70fab268aa08d4471af; clean candidate image 030cf6b73f5468f6a81cdf7921d0fa52a25638adec4931aa3299838326d93b7c (withheld). Overall workflow FAILED only subsequent cp creating candidate.bin: permission denied in container-owned directory. Corrected packaging runs inside the existing build container, without changing host ownership/permissions. Next explicit same-build test combines outstanding native-startup GNOME qualification and packaging; no repeat full-size copier. No binary/private-key publication, firmware acceptance, Recovery Utility writer or physical boot claim. RC1 incomplete; Android off; $0.

ISO 5673faa/run48983980831/job150663094720 passed native option parsing and actual OS assembly; strict repeat failed at byte 39163. All four payload hashes and package inventories still matched; payload-derived GPT GUID is now stable. Four VM boots were skipped, not passed. Matching GRUB source uses wall-clock time for its embedded search UUID/generated files. The next narrow construction fix uses a process-local fixed wall clock via signed Debian faketime, real monotonic time and explicit all-file metadata dates; no host clock setting or library is added to the runtime OS. A small actual GRUB-only repeatability preflight now runs before the expensive OS build; it is explicitly not an OS or boot qualification. Full ISO cmp remains mandatory. Original failure evidence preserved; actual corrected runtime pending.

Candidate GNOME observer now reuses the exact existing current-UID/PID/start-time/current-boot native Shell startup-complete barrier through a read-only CLI that exits before all session mutations. It removes the blind 90-second settling sleep, without changing production GNOME/authentication or host VM deadlines. Three regression tests pass, including wrong UID/PID/message and pre-process-start event rejection. Actual candidate GNOME visual qualification remains open; earlier black frames are not reclassified. This observer change has not been exercised with the candidate kernel yet.

Native Calamares c7efd3f/run48982625238/job150658805989 again passed native wrong/correct authentication and visibly rendered but failed the unchanged accessibility-tree gate. The packaged X11 advertisement probe proves AT_SPI_BUS was already present and matched the session bus; missing advertisement is falsified. No product hook is adopted. Debian Calamares uses Qt 6.8; matching Qt dbusconnection.cpp returns if its session bus is disconnected before consulting X11 AT_SPI_BUS. A fixture-only trial adds the signed Debian dbus-x11 autolaunch helper, retaining exact stock pkexec executable/policy, all original negative/positive auth, accessibility/cancel assertions and deadlines. Exact-scope bounded journal diagnostics run only after the original failure. Fixture construction regression passed; actual runtime and any product adoption pending. No authentication/environment sanitization/X access changes. RC1 incomplete; binaries withheld; Android off; $0.

Qt source: https://raw.githubusercontent.com/qt/qtbase/6.8/src/gui/accessible/linux/dbusconnection.cpp . This is a source-supported hypothesis, not yet a runtime-qualified fix.

ISO mastering trial c7efd3f/run48982621798/job150658795760 failed before boot: grub-mkrescue passes arguments after -- to native xorriso, so mkisofs-style --modification-date/--gpt_disk_guid were rejected. Original failure reports preserved. Corrected native -volume_date uuid and -boot_image any gpt_disk_guid= syntax now has a parser-only preflight before construction. Strict repeat assembly runs before VM boots to fail early; byte comparison and all four boot/isolation assertions remain unchanged. Local identity regressions and Bash syntax passed; actual corrected media qualification pending. Existing native installer and fresh-kernel jobs remain active, not restarted. RC1 incomplete; binaries withheld; Android off; no protected hardware/kernel/Android changes; $0.

Latest checkpoint: Firefox authenticated reboot passed both architectures (48906637857). Chromium x86 passed at d3c1752 and ARM full workflow passed at 6f6e60e (48908903704). Chromium authenticated reboot passed both architectures at 5ff1616 (48977079574). ISO bb7be70 passed four early GDM/media boots, but a38993f and ead930a failed target readiness: native GIS is visible while Plymouth wait blocks graphical.target. 5408f57 passed all four real media boots including active graphical.target; strict ISO repeat failed in GPT metadata despite identical payload components. Explicit deterministic media identity is under qualification. Final current-payload kernel/large-copy replay passed at 6217e5b (48903291452), but subsequent clean-image composition failed an omitted reference-overlay path. Calamares is opt-in staged source, not a qualified disk installer.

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
| Browser choice across reboot | Firefox passed actual authenticated reboot on x86 and ARM at a38993f, run 48906637857. Chromium authenticated reboot passed both architectures at 5ff1616 (48977079574). |
| Chromium choice and application compatibility | x86 passed native install/setup/default/window/locking/remove/refresh/cleanup/fsck at d3c1752, run 48904913750. ARM complete native workflow passed at 6f6e60e (48908903704); authenticated reboot passed both architectures at 5ff1616 (48977079574). |
| Manual metadata refresh | Passed both architectures; this is not an actual package upgrade. |
| Actual package upgrade and protected compatibility families | Open: signed upgrade success, failure/recovery, manual-only behavior, and protected systemd/accessibility override integrity need actual upgrade tests. Pins/holds currently prevent incompatible changes; not a production security-update mechanism. |
| ARM rootfs reproducibility | Historical repeated archives/manifests passed. New 5ff1616 repeat run 48977054389 failed with identical packages and one changed generated C-local-metainfo.xb cache. Next pair at be960f1/48979319724 passed byte-identically (a45ef124…917f01) and native Lite boot. Earlier divergence remains unresolved; failure-only header audit did not execute on matching inputs. No cache mutation/removal adopted. ad60454/48984973348 repeated the same archive and Lite boot successfully. Locked-account-date normalization remains qualified. Separate actual ISO assembly repeat passed ad60454/48984973476. |
| Candidate kernel positive/negative security controls | Current full-payload security/Lite/GNOME process boot assertions passed at 6217e5b, run 48903291452. Original exact kernel/rootfs hashes retained. GNOME candidate visual readiness is separately open; exact stock configuration remains unavailable. |
| Actual full-size installation regression | Passed at 6217e5b, run 48903291452: actual 2,485,125,120-byte GUI cancellation/retry/copy, SHA-256 dda21d6ab91c6a4143e5ba48c195a573cd49a86941145915abb7644ea58a69f7 before installed boot, reboot/security replay and fsck. **This writes a regular image file, not a target disk.** |
| Physical-target installer implementation | Opt-in Debian Calamares profile/native Try-Install frontend implemented; direct native authorization/accessibility/welcome/cancel passed 7c2f33f/48984379059. Full frontend route and disposable target preflight pending. Genuine disposable-disk installation, boot-media/mounted-target isolation, capacity/integrity, confirmation/cancellation/recovery and resulting BIOS/UEFI boot remain open. ARM board-specific installation is not implemented. Preserve the safe existing image-file copier. |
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
| `JR-OS-LiTE-x86_64.iso` | Actual byte-identical repeat and all four BIOS/UEFI CD/virtual-USB boots passed ad60454/48984973476. Base live profile only; not yet a qualified disk installer or signed Secure Boot chain. No download released. |
| `JR-OS-LiTE-Obiwan-ARM64.img` | Frozen 6217e5b clean research composition, actual same-build Lite/GNOME/security/fsck, unchanged isolated DT/FIT-contained kernel and IMG/BIN byte identity passed 9c80379/48985559929. Binaries withheld. Latest-source/live installer integration, firmware acceptance, physical UFS/peripherals and actual Recovery Utility writing remain open. |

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
