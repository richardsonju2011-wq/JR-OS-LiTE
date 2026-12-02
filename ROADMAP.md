# Build 007 roadmap

Build 017 in progress from b6f17a0: VM-first architecture retains crosvm for eventual ARM64/Cuttlefish qualification. An explicit AOSP SDK emulator development backend adds private owned ADB lifecycle, real readiness and JR Settings shortcut controls, without autostart or host-kernel changes. Official API 36 default x86_64 image will be tested on free CI with actual Android boot, Settings, Binder/memfd and running/stopped resource measurements; no Android success or MT8189 compatibility is claimed yet. Installer and physical release gates preserved. Android stays off at OS startup; no target changes or spending.

Build 016 audit from df9caaa: OS payload unchanged; 61 hash-pinned inputs preserve Build 015 virtual installer/kernel/desktop evidence without repeating boots. Pinned target source confirms eDP/USB/EC/power topology and shared RT5682S/RT1019P sound-driver bindings. Offline UFS 112b0000.ufshci disablement matches the reported controller; physical/early isolation stays unqualified. Vendor Mali/Mesa ABI, firmware inventory/licensing, target peripherals/power, current effective firmware policy and production security remain open. Verified source 3cfd0f5 passed all five new targeted Linux CI tests (run 46908870807, job 143558498959); the audit and bounded read-only live collector are tested on synthetic metadata only; collector is for a future separately authorized qualified trial, not a request to boot. See docs/build016-hardware-qualification.md. Android off, no physical binary/Stable, target changes or spending.

Build 015 virtual installer qualification passed at 1ee58f1 (run 46892785155, job 143501051947). The deployed profile replaces the 64 MiB RAM-backed limit with persistent user regular-file targets and 1 MiB streaming. Real GUI cancellation/cleanup/retry, speed/ETA, existing-target rejection and post-copy GPT/SHA verification passed for 2,485,125,120 bytes; maximum sampled installer RSS 44,984 KiB. Installed disk reached the native desktop, passed five restarts, a real reboot/security replay, shutdown and read-only fsck. Live VM passed five restarts and 61 samples/650.16 seconds with desktop RSS 29,700 KiB; real reboot/security replay and shutdown/fsck passed. Resolved kernel configs exactly match Build 014; fresh overlay/UFS/FIT/GPT checks passed. Rootfs repeat was byte-identical; component jobs passed 81 tests per architecture (one Windows-only skip). See hardware/build015-evidence/verification.json, docs/build015-installer.md and prerelease build-015-review. This qualifies only regular-file virtual installation, not physical targets or production first-user provisioning. Firmware/early UFS isolation and production security remain pending. Android stays off; no physical binary, Stable, spending or target changes.

Build 014 virtual qualification is verified at 5708258: fresh kernel/config reproduction, bounded memory/restart/reboot/shutdown checks and native installer file-copy/copy-boot tests. Next qualify an actual supported firmware path and early physical UFS isolation without changing settings; complete root-integrity/signing/policy/update/userdata reviews and full installer/user-provisioning design. Preserve the default 64 MiB safety limit until a reviewed deployment workflow exists. Android stays off; runtime/compositor/BinderFS/pids and actual target KVM/Mali remain prerequisites. Keep physical artifacts withheld.

Build 013 virtual recovery is verified at 6113697, including native desktop, mount/security regressions, fresh DT/UFS/FIT/GPT checks and preserved-rootfs repeat tests. Next qualify firmware acceptance and actual early hardware isolation; complete production key management, root integrity and userspace confinement reviews before any approved physical trial. Retain the stricter mount helper and version-matched library overlay; integrate a reviewed package/update path before deployment. Android remains off and boot binaries withheld.

Historical Build 012 plan (virtual recovery completed by Build 013): resolve the demonstrated systemd proc-fd mount / ChromiumOS NO_SYMLINK_MOUNT incompatibility without removing either security property. Re-run same-kernel QEMU enforcement and desktop tests, then fresh final-DT/UFS/FIT/GPT validation. Compilation of Image/modules/selected DTs is verified at 3d8fe80; runtime success is not. Preserve the rootfs archive, all physical release gates and Android-off startup. Firmware acceptance, reviewed root integrity/policies/key management and physical early isolation still require evidence.

1. Preserve Build 004 on its published branch. Build 005 reproduces the JR components in Debian 13 ARM64 and reached the native desktop under offline QEMU.
2. Identify the physical unit's exact Obiwan SKU and firmware configuration. Review a corresponding MT8189 kernel, modules and FIT. Confirm signing compatibility and prevent any internal-storage writes before an external trial. [Debian build and external-boot path](docs/debian-build.md)

Build 006 adds an offline signed FIT pipeline and storage-disabled DT candidate, while preserving the released rootfs. Finish kernel security review, confirm the existing device signing policy and exact configuration, and verify the actual consumed device tree before any approved physical USB test. Keep offline signature, generic-QEMU disk tests and target boot results distinct.

Build 007 supplies the baseline collector, subsystem inventory, kernel-config report and pending hardware release manifest. Next obtain the target's read-only identity, SKU/FW_CONFIG and FWMP evidence, qualify the corresponding FIT overlays and kernel security configuration, and review early storage isolation. Complete the documented peripheral tests only in an authorized target session. Release the USB image after all hardware reviews pass.
3. Match the exact Obiwan Rev 3 SKU and firmware configuration. Establish external boot with the device's existing settings and verify internal storage stays untouched from early boot through shutdown. On-device checks cover display, GPU, Wi-Fi, Bluetooth, audio, keyboard, touchpad, battery, suspend and thermals.
4. Continue developing the standalone JR components on the ThinkPad and free Linux x64/ARM64 CI. Test the image installer on disposable files and verify storage isolation before any approved external-media workflow. Integrate desktop, Try and Install flows, settings and monitoring into a signed image when a suitable base exists.
5. Pair the on-demand controller with a prepared AOSP guest on an authorized Linux KVM host. Test graphics, launcher behavior and lifecycle. Measure idle behavior before and after integration. Package the tested image, source, build and installation instructions, checksums and hardware results.

## Build 008 next requirements

- Obtain read-only stock controller ancestry, running DT, kernel config and complete firmware/FWMP policy evidence.
- Compile source-matched selected keyboard/audio overlays, merge before isolation, inspect final DT, rebuild and verify FIT.
- Rebuild a security-qualified kernel against the stock baseline; retain source/license provenance.
- Keep physical image withheld: current dev_boot_usb=0 blocks external boot, with no security/firmware changes authorized. Follow docs/build008-compatibility.md and Build 007 runbook.

## Build 009

- Run merged DT, FIT signature, GPT inspection and generic-kernel QEMU disk checks on free ARM64 CI. Preserve rootfs repeat and desktop validation.
- Review actual stock controller ancestry via scripts/collect_storage.sh in an existing authorized shell; no target connection is available to this workspace.
- Stock security baseline, reviewed kernel reconstruction/rebuild and runtime tests are still required. Current dev_boot_usb=0 blocks physical boot under unchanged policy.

- Verify the candidate root-remount fix with journal evidence and successful logind startup. Publish preparation reports only after that stricter GPT test passes.

Build 009 offline integration, root-remount fix, signed FIT/GPT compose, stricter virtual startup, rootfs reproducibility and reports publication are verified. Next required inputs are stock read-only storage ancestry, complete boot/FWMP policy, running DT and kernel security baseline. Then qualify a reviewed kernel and final early isolation path; no physical trial while existing USB policy blocks it.

## Build 010 RC1

- Revalidate native installer review/copy and no-Android-startup behavior, rootfs reproducibility/graphical boot, merged DT/FIT/GPT and generic candidate startup.
- Publish reports only after CI passes. Obtain read-only target ancestry/config/active-policy evidence using docs/build010-hardware-recovery.md.
- Complete security-qualified kernel reconstruction and early isolation review before any separately authorized device trial. Physical success is required for v1.0 Stable.

Build 010 verification and reports publication are complete. Next required inputs: actual stock controller ancestry, current kernel config and active policy. Then review corresponding sources/patches and security-preserving replacement config, rebuild reproducibly, test enforcement, and complete firmware/early-isolation review. Only a separately authorized, policy-compatible physical trial can establish target compatibility; Stable remains blocked.

## Build 011 hardware handoff

1. Wait for user round-1 output from scripts/collect_hardware_qualification.sh.
2. Identify actual controller ancestry and evaluate mode/FWMP/key restrictions from evidence. Request only the appropriate readable stock config in round 2.
3. Compare exact baseline; complete source/key/config/rebuild and runtime security reviews. Match final DT and early isolation path to actual buses.
4. Revalidate only changed inputs as justified. Seek separate USB write/trial permission only after concrete pretrial reviews pass. Never alter firmware/security or internal storage. No Stable or qualified binary until real hardware validation.

Build 011 user update: no authorized Chromebook shell is available. Round-one commands were not executed. Do not enable developer mode or change security/firmware to obtain access. Hardware qualification and physical USB testing remain paused. Previously collected raw outputs may be reviewed if supplied; otherwise an authorized non-shell evidence source must be established before further hardware conclusions. No controller, isolation or firmware acceptance pass is assigned.

Build 011 photo evidence: user photographs show Developer Mode, an alternate-bootloader-not-found error, and entry into the stock external-disk media-wait flow. SHA-256 and provenance are recorded in hardware/build011-photo-evidence.json without republishing images. The external flow is reachable; candidate FIT/key/version acceptance and actual USB boot remain untested. Do not infer effective policy solely from the older local flag or this screen. No changes/actions were performed on the target by this session. Controller, kernel and isolation gates remain pending; do not insert unqualified media into the auto-boot waiting screen.

Build 011 next: verify revised collectors on Linux with trap tools, rebuild/validate final DT with confirmed UFS binding, and retain physical isolation as unresolved. Complete source/config/security design and reviewed rebuild using authorized evidence rather than retrying denied firmware/config queries. Current Guest session and normal firmware report do not authorize developer-key FIT use. Obtain only accessible additional evidence; no policy changes or physical trial.

Round-1 collector correction and offline matching are verified. Continue offline reconstruction using public stock source 0e760c82fdf40d3162b8ddd15cb60a03f8b54c49 and version 152.0.7977.132 release metadata. Verify exact platform/package inputs before treating any generated config as baseline. Do not repeat unavailable config/firmware queries or use pre-reset policy/photos as current. Physical trial and binary release remain blocked.

Build 012: compile pinned public MediaTek reference with reviewed JR changes; debug actual compiler/runtime failures; test signed/unsigned module loading, LoadPin cross-filesystem rejection, ChromiumOS mount rule, dmesg restriction and graphical desktop under the same compiled kernel. Preserve fresh overlay/UFS validation, FIT/GPT and rootfs repeat checks. Document all remaining policy/physical differences.
