# Build 008 target compatibility review

> Historical review: the device was reset before Build 011 round 1. Prior firmware flags/photos are not current evidence. See docs/build011-round1-review.md; do not retry retired firmware-query utilities.

Build 008 continues `8a022b3e62843ee159d4614d772b8c40a8e3320c`. The user supplied live diagnostic values; raw outputs and a direct Chromebook session were unavailable. These are recorded in `hardware/build008-target.json`, without treating them as independently observed tests. The Debian ARM64 rootfs and desktop remain unchanged.

## Device-tree result

SKU 131075 (`0x20003`), FW_CONFIG 1111490560 (`0x42400000`), and the supplied `google,obiwan`, `mediatek,mt8189` compatible strings match the Obiwan family. Applying the source-pinned Obiwan rules selects:

- `mt8189-skywalker-obiwan.dtb`
- `mt8189-skywalker-obiwan-kb.dtbo`
- `mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo`

Touchscreen, panel-follower and keyboard-backlight overlays are not selected. Bit `0x40000000` lies outside these Obiwan overlay masks and is not decoded here. SKU and revision do not directly select these overlays in this YAML. The rule resolution is exact for this source revision; it does not establish equivalence with the running firmware's hardware configuration or probing behavior.

Run `python3 -B scripts/resolve_obiwan.py`. The machine-readable result is `hardware/build008-overlay-selection.json`. Rules come from ChromiumOS kernel `a173fb671d8a9e108e106507a0620ce04cd0648d`, YAML SHA-256 `5a8c932c5590191774640bcc396e5968f7c7e6ccd010a0f5f2cadc9cc8ea3cab`. [Pinned source YAML](https://chromium.googlesource.com/chromiumos/third_party/kernel/+/a173fb671d8a9e108e106507a0620ce04cd0648d/arch/arm64/boot/dts/mediatek/mt8189-skywalker.yaml)

The existing FIT contains the isolated base DT only. The vendor archive supplies no DTBOs. It therefore fails the selected-overlay review. Its offline developer-key signature remains a cryptographic consistency result, not proof of target acceptance. A later candidate must compile the selected overlays from matching source with its bindings, apply them to the symbol-enabled base, run isolation after all overlays, inspect final keyboard/audio/controller properties, rebuild/sign the FIT, and repeat offline tests. Retain upstream license notices. Do not trial the current FIT.

## Firmware decision

Reported firmware is `Google_Obiwan.16378.292.0`; current kernel is `6.6.141-09486-g0e760c82fdf4`. The research kernel is `6.6.119-skw-150+`, from an R150/16700 source recipe. Version differences do not establish firmware ABI compatibility. No exact firmware implementation/key-policy match is verified.

`dev_boot_usb=0` blocks the current external developer-boot path. `dev_boot_signed_only=0` does not prove developer mode, unrestricted keys, or FWMP permission. Preserve both values. Missing evidence includes devsw_boot, FWMP flags/developer-key hash, firmware rollback/key-version requirements and actual FIT selection. There is no authorized route to claim a physical boot under current evidence and unchanged policy. [Firmware-management policy](https://www.chromium.org/chromium-os/fwmp/)

## Storage decision

Reported `/dev/sda`, 59.6 GiB, 14 partitions is likely internal, not confirmed by name or size. UFS commonly appears through SCSI, so the source `ufshci@112b0000` is a hypothesis requiring live sysfs ancestry. The inventory collector now reports drivers at every device ancestor, allowing identification beyond the leaf SCSI disk driver. It reads metadata only and opens no block device.

Collect stock `python3 -B scripts/hardware_report.py` where Python is already available; do not install dependencies or change settings for this step. Review the `/dev/sda` controller ancestry and device-tree binding. The candidate disables MMC, UFS and PCIe, but actual internal isolation remains pending. Inspect the final merged DT and early boot path; eventual external-session inventory must show no enumerated internal storage. Root partition selection, removable flags and read-only mounts alone do not isolate storage. Follow the existing Build 007 runbook before any separately authorized device trial.

## Kernel security decision

Offline configuration review is complete for the inspected vendor config; deployment qualification fails. See `hardware/build008-kernel-review.json`. Strict RWX, KASLR, hardened usercopy, FORTIFY and stack protection are enabled. Module signatures, AppArmor, Yama, LoadPin, ChromiumOS LSM and dmesg restrictions are disabled. This candidate is not accepted as preserving the required security baseline. A stock config/runtime baseline and a reviewed replacement configuration are required, followed by source reconstruction, compilation and runtime enforcement tests. The matching published config establishes provenance, not reproducibility of the binary or completion of source/license obligations. No security setting was changed.

## Release decision and next requirements

`python3 -B scripts/check_readiness.py hardware/build008-readiness.json` must return 2: FIT, kernel qualification and current external-boot policy fail; independent identity confirmation, storage isolation and functional peripheral diagnostics remain unresolved. No physical image is released. Existing QEMU results concern generic virtual hardware, not this FIT or Chromebook.

Continue source preparation without hardware access, but physical qualification needs the missing read-only policy, running DT and controller evidence, a qualified kernel, corrected merged DT, and an existing firmware policy permitting the image. If satisfying policy requires changing security settings, that conflicts with this assignment and is not performed. Display, Wi-Fi, Bluetooth, audio, GPU, input, battery and thermal function remain untested on JR OS. Android remains off at startup. Budget: $0.
