# JR OS Lite development

Build 014 starts at 82174bf. Reproduce the pinned kernel/profile, retain all protections and withhold physical artifacts. kernel/test-extended.sh follows compose.sh and tests a 1024 MiB VM, five desktop service restarts, at least ten minutes of samples, native GUI copy of the real candidate, actual guest reboot/security replay/clean shutdown and a separate boot of the GUI-produced image. Only regular virtual backing files are written. The source audit hardens missing relative mount-source handling; preserve fail-closed lookup. Results remain pending until observed CI execution. Android stays off. No probing or changes on the physical Chromebook.

Build 013 verified source 6113697 boots kernel 6.6.141-jr013+ through graphical.target/logind/native JR desktop under ARM64 QEMU. Mount/security controls, fresh DT/overlays/UFS/FIT checks and same-kernel GPT startup passed; hardware/build013-evidence/verification.json and reports prerelease build-013-review retain evidence. kernel/systemd-jr-mount.h preserves no-symlink target pinning; inaccessible read-only masks gain safe flags, other unsafe file remounts fail. Keep NO_SYMLINK_MOUNT enabled; no insecure fallback. build-systemd.sh precedes build.sh/test-qemu.sh/compose.sh; candidate library versions must match the preserved rootfs. No initramfs workaround, target trial or physical binary release. Firmware/early physical isolation and production security remain pending; Android off.

Recover Build 001 and continue its Git history. Verify the bundle and preserve all advertised refs before changing source. Replay the prior tests before treating their results as current.

Keep PROJECT_MEMORY.md, BUILD_LOG.md, ROADMAP.md, and KNOWN_ISSUES.md current. Record exact build revisions, resource measurements, and observed test results. Label browser previews and hardware tests separately.

Keep Android off at startup. Preserve security, thermal protection, and power management. Obtain approval for system installs, spending, firmware or security changes, and physical disk writes. Keep Chromebook internal storage untouched during development.

Build 007 preserves the Debian 13 ARM64 rootfs. Prioritize the first verified Debian desktop boot on the target. Record rootfs assembly, virtual boot, signing, and physical boot results independently. Follow the Build 007 hardware runbook before any device trial and keep unresolved release reviews pending.

Build 008 records supplied target SKU 0x20003 and FW_CONFIG 0x42400000. Use hardware/build008-readiness.json and docs/build008-compatibility.md. The historical dev_boot_usb=0 observation is not current after the reported reset; leave current flags unchanged and unknown where inaccessible. Do not release or trial the base-only FIT or unqualified vendor kernel.

Build 009 integrates the two source-matched overlays before isolation. Use hardware/build009-readiness.json; successful offline DT/FIT checks never override kernel, firmware or physical isolation gates. Preserve the Debian rootfs and keep boot binaries withheld.

Build 009 reports release is build-009-review-3; downloaded evidence is in hardware/build009-evidence. A candidate-only root fstab entry fixes login state without altering the preserved rootfs archive. Offline DT/FIT/GPT/QEMU checks passed; security, firmware and physical isolation remain blocked.

Build 010 is v1.0 RC1 preparation only. Use hardware/build010-readiness.json and docs/build010-hardware-recovery.md. Stable requires physical validation. Security/config and inventory passes never waive source, runtime, firmware or physical gates. Preserve the released rootfs archive; stage reviewed JR updates into a copy.

Build 010 reports-only prerelease is build-010-rc1; hardware/build010-evidence retains downloaded results. Offline/virtual tests passed for source 79114b28dcfc9b983864a31af71cee9524b33237. Kernel prerequisites and baseline, target ancestry/isolation and firmware remain blocked. No physical binary or Stable release is authorized by RC1.

Build 011 starts at e917086 and pauses for live round-1 output from scripts/collect_hardware_qualification.sh. Use docs/build011-hardware-handoff.md and hardware/build011-readiness.json. Do not infer controller, isolation or effective firmware permission from summaries. After the reported reset, previous boot flags/photos are historical; current inaccessible flags remain unknown. Do not use probing utilities to recover them. Preserve all OS components and keep binaries withheld.

Build 011 round 1 received after a device reset in Guest Mode. Current inaccessible firmware flags are unknown; older flags/photos are historical. Reported internal host is 112b0000.ufshci / ufshcd-mtk / mediatek,mt8183-ufshci. See hardware/build011-round1 and docs/build011-round1-review.md. Collectors must avoid firmware utilities and service queries because the earlier frontend triggered probing. No sudo, probing retry, mode change or physical trial. Candidate security and physical isolation remain unqualified.

Build 011 round-1 tested source 3606c0b passed revised collector trap tests and fresh final-DT UFS validation. Current source/runtime observations and candidate-gap reports are in hardware/build011-round1; see docs/build011-round1-review.md. Exact stock-source prefix resolves to 0e760c82fdf40d3162b8ddd15cb60a03f8b54c49, but source fragments are not an exact target config. No privileged retries or physical trial; firmware/security/isolation qualification remains open.

Build 012 compiles pinned public kernel 0e760c82fdf40d3162b8ddd15cb60a03f8b54c49 from the documented ARM64 MediaTek fragments plus kernel/jr-debian.config. This reference is not exact stock config. Development module keys stay transient and must never be uploaded/cached; only reports/configs/logs may be published. QEMU uses this compiled kernel. Keep physical binaries withheld and Android off.

Build 012 tested source 3d8fe80 compiles Image/modules/base DTB and selected overlays. QEMU reaches /sbin/init, then ChromiumOS NO_SYMLINK_MOUNT rejects systemd proc-fd mounts of sysfs/securityfs; PID 1 freezes. Runtime probes/desktop and new FIT/GPT verification did not pass. Preserve both kernel mount restrictions and systemd race protection while designing a reviewed compatibility fix. Independent generic-Debian desktop/rootfs repeats and component tests passed; they cannot qualify this kernel. Evidence: hardware/build012-evidence/verification.json. No physical binary release or target trial.
