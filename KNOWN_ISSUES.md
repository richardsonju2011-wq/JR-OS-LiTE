# Known issues

Build 017 verified development Android at 3ec7a16: two actual AOSP API35 x86_64 boot/Settings/Binder8/BinderFS/sealed-memfd/stop cycles passed through native JR controls inside isolated Debian13 CI (run 46915934487, job 143583778637). Explicit guest allocation 2560MiB accounts for observed SDK floor. Running aggregate RSS peaks 3,321,736/2,626,096KiB; short-window CPU 47.62%/90.25% of one core. Before start and both stopped windows: zero SDK/runtime processes, CPU and RSS. SELinux stayed Enforcing; screenshots are actual ADB captures. 84 component tests per architecture and fresh byte-identical ARM64 rootfs/native desktop passed. Core kernel controls, UFS logic and installer source unchanged; large installer evidence is reused. VM-first crosvm/Cuttlefish remains the ARM64 target design, not a booted guest: free ARM runner lacks /dev/kvm, repository has no self-hosted runners, official Linux SDK emulator archives are x64 only. SDK guest is a dated userdebug/test-key development image, not production-qualified. Actual JR ARM64, crosvm, Mali and MT8189 operation remains blocked. See docs/build017-android.md and hardware/build017-evidence. Android off at startup; no physical binaries, Stable, Chromebook changes or spending.

Build 016 audit from df9caaa: OS payload unchanged; 61 hash-pinned inputs preserve Build 015 virtual installer/kernel/desktop evidence without repeating boots. Pinned target source confirms eDP/USB/EC/power topology and shared RT5682S/RT1019P sound-driver bindings. Offline UFS 112b0000.ufshci disablement matches the reported controller; physical/early isolation stays unqualified. Vendor Mali/Mesa ABI, firmware inventory/licensing, target peripherals/power, current effective firmware policy and production security remain open. Verified source 3cfd0f5 passed all five new targeted Linux CI tests (run 46908870807, job 143558498959); the audit and bounded read-only live collector are tested on synthetic metadata only; collector is for a future separately authorized qualified trial, not a request to boot. See docs/build016-hardware-qualification.md. Android off, no physical binary/Stable, target changes or spending.

Build 015 virtual installer qualification passed at 1ee58f1 (run 46892785155, job 143501051947). The deployed profile replaces the 64 MiB RAM-backed limit with persistent user regular-file targets and 1 MiB streaming. Real GUI cancellation/cleanup/retry, speed/ETA, existing-target rejection and post-copy GPT/SHA verification passed for 2,485,125,120 bytes; maximum sampled installer RSS 44,984 KiB. Installed disk reached the native desktop, passed five restarts, a real reboot/security replay, shutdown and read-only fsck. Live VM passed five restarts and 61 samples/650.16 seconds with desktop RSS 29,700 KiB; real reboot/security replay and shutdown/fsck passed. Resolved kernel configs exactly match Build 014; fresh overlay/UFS/FIT/GPT checks passed. Rootfs repeat was byte-identical; component jobs passed 81 tests per architecture (one Windows-only skip). See hardware/build015-evidence/verification.json, docs/build015-installer.md and prerelease build-015-review. This qualifies only regular-file virtual installation, not physical targets or production first-user provisioning. Firmware/early UFS isolation and production security remain pending. Android stays off; no physical binary, Stable, spending or target changes.

Build 014 bounded virtual qualification passed at 5708258. Remaining release blockers: current firmware acceptance/early physical isolation, MT8189 peripherals/thermals/power, verified-root integrity, production signing/update custody and reviewed confinement/userdata/recovery. Deployed installer remains 64 MiB temporary-only; only standalone file-workspace copying and copied-image multi-user/logind boot were validated, not physical install or user provisioning. Kernel config reproduces Build 013 (jr013 suffix retained). Binder/memfd/KVM compile support does not establish Android readiness: no runtime/compositor tools, BinderFS/pids controller disabled, target KVM/Mali unverified. Android off; no physical binary/Stable. Detailed report: docs/build014-qualification.md.

Build 013 resolves the virtual kernel/systemd boot blocker at 6113697: actual ARM64 kernel mount/security controls, logind, graphical.target/native JR desktop and fresh FIT/GPT tests passed. Physical firmware acceptance, MT8189 hardware/early isolation, verified-root integrity, production key custody and userspace confinement policy coverage remain unqualified. File bind remounts support a deliberately stricter subset; the development library overlay must remain version-matched and a future package/update path must preserve the fix. No physical boot binary is released. See docs/build013-boot.md.

Historical Build 012 blocker (resolved by Build 013): the new public-source ARM64 kernel compiles, but its ChromiumOS no-symlink mount restriction rejects systemd's proc-fd mounts of sysfs/securityfs. QEMU reaches init and freezes; runtime enforcement and new-kernel desktop remain untested. Preserve the restriction and systemd's race-safe destination handling when implementing a compatibility fix. New FIT/GPT validation was skipped after this failure. See hardware/build012-evidence/verification.json. Historical firmware flags below are superseded by post-reset unknown current permissions; no binary or physical trial is qualified.

| Issue | Evidence and remaining requirement |
| --- | --- |
| ChromiumOS build host | The ThinkPad measured about 7.76 GiB RAM and 27.42 GiB free initially, with zero WSL distributions. Standard hosted CI can run components. A full build needs access to an authorized x86-64 Linux builder with SDK chroot and mount privileges, 32 GB RAM and 200 GB free at build time. |
| Public base image | Public archive search found no Skywalker or Obiwan image, and anonymous access could not list the prebuilt package bucket. Resolve the inherited binhosts and full dependency closure inside a matching Skywalker sysroot. Image contents, actual signing and kernel/FIT remain untested. Mali redistributability requires review. |
| Rev 3 external boot | The handoff reports enabled USB boot permission. The exact SKU, firmware signing policy and internal-storage isolation remain open. Physical boot and all target hardware tests are pending. |
| Desktop and installer | Native Portage jobs built and verified the JR package payload on ARM64 and x86-64. The ChromiumOS integration still needs Skywalker dependency resolution and an Exo/Sommelier/Xwayland login test. The image session limits the installer to temporary files. |
| Android | ARM64 artifact and profile checks are tested. The guest artifacts, actual boot, KVM on the Chromebook, and guest display and graphics acceleration remain unverified. |

## Debian Build 005

| Issue | Remaining requirement |
| --- | --- |
| Physical boot | Obtain the exact Obiwan Rev 3 SKU, a reviewed board kernel/FIT accepted under the existing firmware policy, and proof of internal-storage isolation before a USB trial. |
| Input, audio and GPU | The vendor candidate's publisher reports built-in-keyboard issues and an audio-driver startup crash. The referenced Quigon port does not verify the 100e. Test the exact hardware and qualify the kernel and Mesa stack before promising acceleration. |
| Android | The base image launches no Android runtime. Waydroid requires a Wayland session and verified Binder/container support. crosvm requires verified target KVM and a working guest. |
| Build history | The ChromiumOS SDK and Portage blockers above refer to Build 004. Debian rootfs and virtual boot use the standard free ARM64 runner. |
Build 005 repeat builds produced differing D-Bus machine IDs. Build 006 corrected that template, and two observed builds then matched byte for byte. The original published Build 005 rootfs remains preserved. GPT/ext4 candidate files still use per-build generated identities.

## Build 006 hardware gates

The public vendor kernel lacks several security modules and has reported audio and keyboard issues. Its generic Obiwan DTB is a family match. The exact Rev 3 SKU, active FIT overlays, current firmware key restrictions, and physical storage isolation remain unverified. DT status changes and an offline developer-key signature do not establish those hardware properties. See the Build 006 runbook for the read-only policy collector and validation steps.

Build 007 has no connected Chromebook. Its target inventory and all six release-review categories remain unresolved. The FWMP key-data hash must be compared correctly with the candidate signing material; the hash of a public-key file alone cannot establish that match. PCI Wi-Fi is intentionally unavailable in the storage-isolation candidate. Kernel and overlay qualification must precede physical testing. [Current hardware runbook](docs/build007-hardware.md)

## Build 008 blockers

- Supplied dev_boot_usb=0 prevents current external developer boot; dev_boot_signed_only=0 alone is insufficient permission. Older USB-enabled historical observation is superseded.
- Candidate lacks selected kb and rt5682s-rt1019p DT overlays.
- Vendor kernel fails deployment security qualification; current stock baseline and reviewed rebuilt kernel are missing.
- /dev/sda internal identification is provisional until live bus/driver ancestry is supplied. Final DT and physical isolation remain unverified.
- No exact firmware/FIT selection or physical peripheral functionality has been verified.

## Build 009

- Source-matched overlay integration is implemented; await Linux compilation/merge validation before treating offline checks as passed.
- Vendor kernel is rejected for physical release; see hardware/build009-kernel-qualification.json. Completing deployment qualification requires missing stock baseline plus a reviewed rebuild and runtime evidence.
- No live target connection or raw storage ancestry was supplied. /dev/sda controller and physical isolation cannot be confirmed from the summary.
- Current USB boot policy remains disabled; Android guest and GPU acceleration remain untested.

- Build 009 follow-up diagnosed login-manager failures as read-only candidate /var/lib. Candidate staging now adds a root-only fstab remount entry; base rootfs archive remains unchanged. The first report workflow failed on a missing disposable-container Python dependency, corrected in fd054eb. Await stricter rerun before treating the login fix as verified.

Build 009 final verification supersedes pending offline integration/remount notes: all final DT checks passed, login management started and report upload succeeded. No service-start failures were reported in the final generic test; this is not full service-health qualification. Physical controller/isolation, firmware acceptance and security-qualified kernel remain blockers. First two review tags failed before releasing anything; build-009-review-3 is the published reports release.

## Build 010 RC1 gates

- Kernel still fails JR Debian prerequisites; stock active-policy baseline, reviewed source/rebuild, key custody and runtime enforcement missing.
- Target controller ancestry and physical isolation unknown. Metadata assessor rejects unknown/empty evidence and non-USB devices but cannot qualify earlier boot.
- dev_boot_usb=0 remains preserved and blocks existing external developer boot. No qualified boot binary or Stable release.
- Android requirements panel is metadata only; controller endpoints remain simulated in tests. Actual Android guest boot and accelerated graphics are untested.

Build 010 final CI supersedes pending virtual checks: native GUI, repeat rootfs, final DT/FIT/GPT and generic disk startup passed. Final QEMU report has no service-start failures, but full service health and MT8189 execution are unqualified. All physical/security gates listed above remain unresolved; no Stable designation. Exact diagnostic commands and recovery limitations are in docs/build010-hardware-recovery.md.

## Build 011 pause

- Waiting for complete live round-1 output; no controller identification or physical isolation result available. Do not assume UFS solely from sda.
- Historical claim that local dev_boot_usb=0 alone conclusively blocks every effective USB path is superseded: FWMP and applicable firmware overrides must be evaluated. Current permission is unknown, not approved. Preserve all flags.
- Vendor security prerequisite failures remain; stock baseline and active policy are missing, as are reviewed rebuild and enforcement tests. Collection alone cannot qualify that kernel.

Build 011 user update: no authorized Chromebook shell is available. Round-one commands were not executed. Do not enable developer mode or change security/firmware to obtain access. Hardware qualification and physical USB testing remain paused. Previously collected raw outputs may be reviewed if supplied; otherwise an authorized non-shell evidence source must be established before further hardware conclusions. No controller, isolation or firmware acceptance pass is assigned.

Build 011 photo evidence: user photographs show Developer Mode, an alternate-bootloader-not-found error, and entry into the stock external-disk media-wait flow. SHA-256 and provenance are recorded in hardware/build011-photo-evidence.json without republishing images. The external flow is reachable; candidate FIT/key/version acceptance and actual USB boot remain untested. Do not infer effective policy solely from the older local flag or this screen. No changes/actions were performed on the target by this session. Controller, kernel and isolation gates remain pending; do not insert unqualified media into the auto-boot waiting screen.

Build 011 round-1 update supersedes the earlier no-results pause. UFS controller identity is confirmed by the user diagnostic summary and matched offline to a disabled candidate node; physical isolation is not qualified. The old collector caused reported indirect probing and is retired; use current metadata-only replacements only if new collection is justified. Current flags after reset are unknown where denied. Kernel lacks observed stock LSM support and remains rejected; exact config/enforcement, reviewed rebuild and current signing-policy acceptance remain missing. No boot binary released.

Build 011 verification update: replacement collectors passed Linux trap-tool tests on x86-64 and ARM64. Fresh candidate DT UFS binding/disabled-node, FIT/GPT and generic boot checks passed. These do not qualify actual internal-storage isolation or current firmware acceptance. Source version/fragment leads are saved, but exact stock merged config/build selection and reviewed security-preserving replacement are still missing.

Build 012 initial implementation is unverified until compilation/runtime CI completes. Public reference differs from exact stock package/toolchain. SELinux and AppArmor can be compiled together but only one major LSM can be active; loaded userspace policy coverage remains unqualified. Transient module key prevents claiming byte-identical kernel rebuilds across fresh CI keys. Physical firmware acceptance/isolation remain unknown. No physical boot binary release.

Build 012 first run 46762442789 was NOT a successful build despite its green status: workflow pipelines lacked pipefail, hiding docker failures behind tee. Detailed log review found a real JPEG driver error: an error pointer passed to the integer dev_err_probe argument. No Image, modules, runtime tests or FIT were produced. Corrected workflow shell failure propagation and added a narrow PTR_ERR source fix rather than suppressing the type error. Earlier commentary based on step summaries is retracted; configuration reconstruction/checks were the only kernel-stage success in that attempt. No binary was released.
