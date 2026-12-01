# Build log

## 2026-11-30

- Initial workspace listing was empty. The GitHub remote advertised zero refs and returned HTTP 409 for the short Build 001 commit before recovery.
- The ThinkPad reported model 20T3S73600, 8 logical processors, 8,333,692,928 bytes of RAM, and 29,440,425,984 bytes free on C: at initial inspection. WSL had zero installed distributions.
- Read the supplied handoff and verified the complete Git bundle with SHA-256 `6c63568cf39a84e7568fdb106cd1e5f71836bb2dc0003804f2d7ab6a2faf9202`. Imported both original refs and preserved copies under `refs/recovery/build-001/heads/`. `git fsck --full` passed.
- Recovered `main` at `f1f0fd67119f8fc1934e7ee58b465636c49d5a62` and `build-001` at `e458a15c61ba9bfa45b432ecdb64f3638e101f9f`. Created `build-002` from the original Build 001 commit.
- Build 001 replay on native Windows passed three Python tests. Three fixtures failed because they require POSIX permission and shebang behavior. Both JavaScript checks passed using portable Node 24.22.3. All six original Python tests passed in the workspace-local MSYS2 Python environment, and the unchanged Build 001 workflow passed all three steps on Ubuntu. [Build 001 workflow](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46527165079)
- Git Credential Manager browser authentication enabled publishing. Pushed the recovered refs atomically and confirmed both exact hashes remotely.
- Pinned upstream snapshot 89130. Implemented resource and manifest checks, logged build stages, and GPT layout and SHA-256 reporting for regular image files. Reviewed the pinned public Skywalker and Obiwan configuration and verified the pinned Mali download against its manifest hash.
- Build 002 passed nine wrapper tests, eight synthetic image tests, and both JavaScript checks on the ThinkPad with Python 3.12 and Node 24.22.3. The command-line dry run printed both pinned stages and the actual execution flag rejected Windows before invoking an upstream command. The Build 001 browser preview remains a browser preview.
- Published Build 002 implementation at `06e38b2fc729c45364098581a24453eaf7085140`. All four validation steps passed on the Ubuntu GitHub Actions runner for that exact commit. [Build 002 workflow](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46527736055)
- Full package resolution, compilation and physical-device testing require a suitable Linux builder and a supported external boot path.

## No-purchase component development

- Verified the Google recovery catalog entry for `^OBIWAN-NJHT.*`, version `16868.24.0`, and its listed ZIP's HTTP 200 response and 3,032,360,665-byte length. Searched 666 public ChromiumOS archive prefixes. No Skywalker or Obiwan prefix was found. Recovery and generic image payloads were not downloaded or booted. [Source and alternatives](docs/alternatives.md)
- Added a native JR desktop with a manually refreshed system snapshot, a graphical file installer, an opt-in crosvm controller, and optional Android app shortcuts for an already authorized local guest connection. The file installer copies in 1 MiB chunks and never opens a physical disk for writing. The crosvm controller uses read-only guest media and the upstream sandbox.
- On ThinkPad Python 3.12/Tk 8.6, opened and exercised all three desktop tabs. Verified no runtime process at startup. Used the real graphical installer action to create a byte-identical synthetic GPT image and verified its completion and staging cleanup. Python suites on Windows passed 39 tests, with five Linux-only and one symlink-permission skip. Both JavaScript checks passed. A portable POSIX run exercised symbolic-link rejection.
- One five-second idle sample of the native desktop, without a guest, took 0.047 CPU seconds over 5.016 seconds wall time with a 34,226,176-byte working set and 18,350,080 private bytes. C: had 28,249,903,104 bytes free at measurement. This is a ThinkPad process sample. ChromiumOS, Android, and Chromebook power usage were not measured.
- First dual-architecture CI run passed the backend tests on both runners and exposed a missing Python Tk module at the desktop test step. Used workspace-local extraction of Ubuntu packages for the rerun without installing system dependencies. [Initial CI run](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46529416512)
- Both standard Ubuntu x64 and ARM64 jobs passed at `2ff93f69cf79daad30ecdc958469faf1a01e0eff`, including the final supervisor's nine tests. Neither job had usable KVM access. Added the native graphical installer copy as an automated Xvfb test. [Component validation](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46529895696)

## Build 003 · 2026-12-01

- Branched from published `54e081d2c710ef4846b1c0a5cefdef65daa9dc71`. Verified the pinned stable Skywalker BSP's dependency anchor and base profile layout. Added temporary overlay staging and recorded its file hashes during tests.
- Implemented a ChromiumOS post-login job and launcher using the existing JR desktop, image-file installer and Android controller. The installer respects the integrated session's temporary output boundary. Android still requires an explicit action and guest profile.
- Implemented a checked ARM64 guest profile and a read-only KVM API/DRM probe. The Windows ThinkPad probe returned no Linux KVM or DRM path. The real target and a prepared AOSP guest were unavailable.
- Python tests passed on the ThinkPad, including native Tk, overlay rollback, installer destination limits, Android profile loading, and wrong-architecture and sparse-disk rejection. Bash syntax and both JavaScript checks passed.
- Checked the available Codex Cloud environment configurations and public CI options. No authorized full builder was verified. No image was composed, booted, or written to physical media. [Build infrastructure](docs/build-infrastructure.md)
- Build 003 implementation `4ac82098a944f17c4f871ecee887dc7aa200a86d` passed both Ubuntu x86-64 and ARM64 component jobs. Each ran 52 Python tests with one Windows-only skip, both JavaScript checks, and shell syntax checks. Both probes reported no local KVM API or DRM render driver. The pinned ARM64 common kernel fragment enables KVM, while the final Skywalker kernel and Rev 3 hardware remain unverified. [Build 003 CI](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46635297283)

## Build 004 · 2026-12-01

- Branched from published `784ca8f50695551feb7037ca072f7c7759dd0b35`. Measured 31,750,320,128 bytes free on the Windows host. No Linux SDK/sysroot was initialized.
- Confirmed the pinned Chromite dependency and binary-only flags and the pinned Xwayland ebuild. Anonymous prebuilt bucket listing returned HTTP 401. The public image archive had no Skywalker entry. The complete package closure remains unresolved pending the Skywalker SDK.
- Added dependency-only, prebuilt-only and JR-package stages and standard `SHA256SUMS` output for a successful compose. Build wrapper tests passed locally. No full compose or image checksum was generated.
- At `bd6f46e648c383d1c10546fe06012eaeee1dccc1` both Linux component jobs and both genuine Portage package-phase jobs passed. The native ARM64 and x86-64 builds verified the packaged launcher, Upstart job and Python payload. No target login session, firmware, or physical storage was exercised. [Build 004 CI](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46636422170)

## Build 005 · 2026-12-01

- Branched from `64698037a15e1549499f3dba48dad5a3597afd06`. Switched the root filesystem to Debian 13 ARM64 and the JR session to LightDM, Openbox and systemd. Existing desktop, installer, inspector and Android components were retained.
- Verified the MIT license and Quigon scope of the zoan37 reference. Inspected the checksum-verified 58 MB public vendor-kernel release and its `google,obiwan` device-tree compatibility. No port code or kernel binaries were added to the project. The release does not identify the project's exact Rev 3 unit.
- The first native Debian rootfs built successfully. QEMU showed a mapped JR desktop and powered off. The test returned failure because the serial login prompt prefixed the readiness marker, so strict log matching was corrected. The dated-snapshot run `46638686303` then passed with a 199 MiB compressed rootfs. At desktop readiness, the 1.5 GiB guest reported 1,316,984 kB available of 1,501,872 kB total. This is a software-emulated VM sample. Added Debian `kmod` and `udev` to make module loading explicit.
- Developed the regular-file-only Depthcharge composer and tested its root command-line checks. A reviewable signed kernel/FIT for the exact target and physical isolation evidence remain missing. No physical boot attempt or storage or firmware change took place. [QEMU validation](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46638686303)
- Build 005 commit `fe214783170b1e2966f9a07e018525d2214ede7d` passed component CI and the Debian QEMU desktop boot. The guest reported 1,312,400 kB available of 1,501,872 kB total. Repeated package inventories matched, while archive SHA-256 values differed. Byte-for-byte rootfs reproducibility remains unresolved. Tagged `build-005-debian` for a separately boot-checked rootfs release.
- Published the Build 005 Debian prerelease after release job `46715779948` passed the QEMU desktop boot. The 208,172,631-byte rootfs has SHA-256 `19efaf9f3a5833adbe6965b0806c5701f50eee9bd65d77baf58348ce9dd98bb4`. Package inventory, source snapshot and checksums are included. [Release](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-005-debian)
- Build 006 began from `b7c4be14a3b695b16973cc5a2c47eb36b2cb35dd`. Reused the Build 005 rootfs by its exact release SHA-256. The initial signed FIT build exposed Debian's missing standalone dump_kernel_config command, corrected to futility's subcommand. The offline FIT/signature/GPT compose then passed at `eaeecbf707d9fc186b888d3d0138ced1b6de28d4`. Controller matching was tightened to preserve pin and shared configuration nodes. No physical disk or firmware actions were taken.

- The complete-disk QEMU test exposed a missing protective MBR in the file composer. Added `cgpt boot -p` and normalized the root UUID for the generic-kernel test. The rootfs comparison found only `/var/lib/dbus/machine-id` differed between the observed repeated builds. Replaced it with a link to the first-boot systemd machine-ID template in the new rootfs recipe.

- The rootfs repeat comparison at `714031b09bb1883f9308288205ebd9b7386e37e6` matched byte for byte and its desktop smoke test passed. The complete GPT image at `7d2095e6c670dabb255202f33d6822224f4e35c0` reached Debian multi-user startup using the generic QEMU kernel, preserving its source hash. The signed vendor FIT was verified offline, while physical MT8189 execution and firmware trust remain untested. [Disk validation](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46718735832) · [Rootfs validation](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46718628712)

- Published tag `build-006-review` after release job `46719426774` passed FIT signing, composition and generic-kernel QEMU tests. The report records a 1,679,818,752-byte candidate with SHA-256 `44a0938971eb27c4c2422d80acf468ef2e03c03dbc6d43990776ff82644cdfae`. The DT disables the two MMC controllers, UFS and PCIe host. The release contains verified reports and checksums. Kernel binary redistribution and hardware use await the security, source and device checks. [Preparation reports](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-006-review)

## Build 007

- Branched from `11c7972fe24fcd8f4950491852a9f9032259801d`. The released rootfs and its reproducibility fix were preserved.
- Verified that the vendor archive config matches the published config byte for byte. Reviewed its enabled kernel protections and disabled security/module-signature features. Retrieved the source FIT YAML and documented the exact Obiwan FW_CONFIG masks for touchscreen, panel, keyboard and audio. No exact target SKU or firmware evidence is available.
- Added read-only policy and hardware collectors, explicit kernel enabled/disabled/unknown reporting, and a six-category evidence manifest. The readiness command returns exit 2 with all hardware reviews unresolved. Windows tests passed the three applicable cases with one symlink-permission skip. No device access or physical storage writes occurred.

- Commit `85a6b400fe268e9c73f958882c0f033bd11f4c72` passed both x86-64 and ARM64 component jobs, including all four hardware-evidence tests and native Linux inventory invocation. The rootfs repeat and desktop job passed, as did FIT preparation, composition and generic-kernel GPT boot. These tests provide no new target hardware evidence. [Components](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46721816765) · [Rootfs](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46721817111) · [Preparation](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46721816622)

- Published `build-007-review` after tagged preparation job `46722401251` passed. Downloaded the published kernel review and readiness reports and confirmed all six hardware review categories remain unresolved. The release contains reports and checksums only; no external USB binary was released. [Build 007 reports](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-007-review)

## Build 008

- Continued from `8a022b3e62843ee159d4614d772b8c40a8e3320c` on build-008. Recorded the user diagnostic summary with explicit provenance and missing raw evidence. Resolved FW_CONFIG rules into a reproducible selection report and added regression tests. Added read-only controller ancestry for UFS/SCSI identification.
- Completed offline vendor config assessment: deployment qualification fails pending baseline and reviewed rebuild. Candidate FIT lacks both selected overlays. Reported USB boot policy blocks a trial under unchanged settings. No firmware, settings, device nodes or physical disks were modified. No new rootfs, FIT or hardware boot result is claimed.
- Local resource observation: 8,138,372 KiB visible RAM, 2,007,244 KiB free. Small Python tests only; no local OS compilation. Budget $0.

- Verified source commit `e263aa67f784314a2892f346a10c57b9b1d133c5`: x86-64 and ARM64 component CI passed, including all five hardware-evidence tests and three overlay tests. Local Windows had two expected symlink-privilege skips; Linux covered them. Pinned upstream YAML was re-fetched and its SHA-256 matched. Fresh ARM64 rootfs repeat comparison and generic-kernel QEMU graphical desktop test passed. No target hardware trial occurred. [Components](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46737634922) / [Rootfs and virtual desktop](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46737634890).

## Build 009

- Branched from 0709a771fa64c94e24b77f70a5cc958043b3c38c. Replayed three overlay tests and five hardware-evidence tests: applicable Windows tests passed, two symlink tests skipped for existing Windows privileges. No settings changed.
- Retrieved selected DT overlay sources and bindings from kernel a173fb671d8a9e108e106507a0620ce04cd0648d, retaining original bytes, hashes and licenses. Added compilation, merge-before-isolation, final DT checks and a negative missing-keymap regression. Tests on Linux pending at this commit.
- ThinkPad observed 8,138,372 KiB visible RAM, 1,937,016 KiB free and 35,205,574,656 bytes free disk. Used source/component work locally and existing free public ARM64 CI for disposable Linux builds. Budget $0; no system installs, physical writes or firmware actions.
