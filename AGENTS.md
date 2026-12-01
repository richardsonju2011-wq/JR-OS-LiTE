# JR OS Lite development

Recover Build 001 and continue its Git history. Verify the bundle and preserve all advertised refs before changing source. Replay the prior tests before treating their results as current.

Keep PROJECT_MEMORY.md, BUILD_LOG.md, ROADMAP.md, and KNOWN_ISSUES.md current. Record exact build revisions, resource measurements, and observed test results. Label browser previews and hardware tests separately.

Keep Android off at startup. Preserve security, thermal protection, and power management. Obtain approval for system installs, spending, firmware or security changes, and physical disk writes. Keep Chromebook internal storage untouched during development.

Build 007 preserves the Debian 13 ARM64 rootfs. Prioritize the first verified Debian desktop boot on the target. Record rootfs assembly, virtual boot, signing, and physical boot results independently. Follow the Build 007 hardware runbook before any device trial and keep unresolved release reviews pending.

Build 008 records supplied target SKU 0x20003 and FW_CONFIG 0x42400000. Use hardware/build008-readiness.json and docs/build008-compatibility.md. Current dev_boot_usb=0 supersedes historical enabled reports; preserve it. Do not release or trial the base-only FIT or unqualified vendor kernel.

Build 009 integrates the two source-matched overlays before isolation. Use hardware/build009-readiness.json; successful offline DT/FIT checks never override kernel, firmware or physical isolation gates. Preserve the Debian rootfs and keep boot binaries withheld.

Build 009 reports release is build-009-review-3; downloaded evidence is in hardware/build009-evidence. A candidate-only root fstab entry fixes login state without altering the preserved rootfs archive. Offline DT/FIT/GPT/QEMU checks passed; security, firmware and physical isolation remain blocked.

Build 010 is v1.0 RC1 preparation only. Use hardware/build010-readiness.json and docs/build010-hardware-recovery.md. Stable requires physical validation. Security/config and inventory passes never waive source, runtime, firmware or physical gates. Preserve the released rootfs archive; stage reviewed JR updates into a copy.

Build 010 reports-only prerelease is build-010-rc1; hardware/build010-evidence retains downloaded results. Offline/virtual tests passed for source 79114b28dcfc9b983864a31af71cee9524b33237. Kernel prerequisites and baseline, target ancestry/isolation and firmware remain blocked. No physical binary or Stable release is authorized by RC1.

Build 011 starts at e917086 and pauses for live round-1 output from scripts/collect_hardware_qualification.sh. Use docs/build011-hardware-handoff.md and hardware/build011-readiness.json. Do not infer controller, isolation or effective firmware permission from summaries. dev_boot_usb=0 remains unchanged; review FWMP and applicable overrides before drawing an effective-policy conclusion. Preserve all OS components and keep binaries withheld.
