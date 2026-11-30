# Skywalker / Obiwan hardware

The requested target is Lenovo Chromebook 100e Gen 5 MTK, Obiwan Rev 3. Public ChromiumOS sources identify Skywalker as the reference board for MT8189. Google's coreboot configuration includes Obiwan in the Skywalker family, and ChromeOS 6.6 kernel changes show SKU and firmware configuration selecting Obiwan device-tree overlays. Build with the `skywalker` target. Confirm the exact unit's model, SKU and board revision before treating Rev 3 as supported. [Skywalker overlay](https://chromium.googlesource.com/chromiumos/overlays/board-overlays/+/main/overlay-skywalker/), [Coreboot board configuration](https://chromium.googlesource.com/chromiumos/third_party/coreboot/+/38937ce4582ed8e868bf383c68ef74ca5c90854f/src/mainboard/google/skywalker/Kconfig), [Obiwan device-tree changes](https://chromium-review.googlesource.com/c/chromiumos/third_party/kernel/+/7065071)

Upstream added Obiwan to the Skywalker firmware build project list. That change establishes a build target for firmware and does not establish that the stock firmware will accept a locally built USB image. Build 001 retains the existing firmware, signing and write-protect posture. No Chromebook was booted or modified. [Obiwan BSP change](https://chromium.googlesource.com/chromiumos/overlays/board-overlays/+/7ef8b1f0655b99bc487a84a6967d24ef692c2406), [Coreboot verified boot device list](https://doc.coreboot.org/security/vboot/list_vboot.html)

| Subsystem | Evidence and acceptance checks |
| --- | --- |
| Graphics | The MT8189 overlay references Mali Valhall userspace. Resolve build and redistribution availability, then verify the display, compositor and Chromium GPU status on the exact SKU. Record software rendering as such if present. |
| Thermal and power | Keep upstream kernel and device-tree limits, EC integration, DVFS and power services. Compare temperature, throttling, battery and USB-C charging behavior with stock. Check lid suspend, wake and resume. |
| Security | Check verified boot, write protection and TPM behavior against stock once an approved boot path exists. Preserve firmware state. |
| Peripherals | Verify keyboard, touchpad, audio, camera, Wi-Fi, Bluetooth and USB against the exact SKU. |
| Internal storage | Establish read-only isolation from early boot before trying a custom image on hardware. Verify boot, session and shutdown leave internal storage untouched. |

[MT8189 profile](https://chromium.googlesource.com/chromiumos/overlays/board-overlays/+/7bbfed9ef8ed538eef50f318ac7cf803306e96cf/chipset-mt8189/profiles/base/make.defaults), [Mali package update](https://chromium.googlesource.com/chromiumos/overlays/board-overlays/+/e477d24c26e27b42695b35e9f8951b0e38dcbdc1)

## Build 002 upstream checks

The pinned public project configuration includes Obiwan, and the pinned kernel checkout maps Obiwan's FIT configuration to firmware-selected touchscreen, keyboard, and audio device tree overlays. The pinned Mali Valhall package download matched its manifest SHA-512. Its `Google-TOS` license requires review before image redistribution. Full dependency resolution and on-device acceleration remain untested. [Obiwan configuration](https://chromium.googlesource.com/chromiumos/project/+/289ea28d6dafcf2c83b4d225138c6b0299f825d9/skywalker/) · [FIT configuration](https://chromium.googlesource.com/chromiumos/third_party/kernel/+/4e3f40946663203016c05594b3001fc50890be5b/arch/arm64/boot/dts/mediatek/mt8189-skywalker.yaml) · [Pinned Mali ebuild](https://chromium.googlesource.com/chromiumos/overlays/board-overlays/+/5e9aa5037f8a3cdacc8592caeb8ca6d268a93d99/chipset-mt8189/media-libs/mali-drivers-valhall-bin/mali-drivers-valhall-bin-44.1_p25.ebuild)

The Build 001 handoff reports USB boot permission enabled. Kernel signing acceptance must be checked independently under the device's existing firmware management policy and boot settings. The handoff also reports kernel 6.6.141, MediaTek DRM and Mali drivers, and Binder and memfd facilities on stock ChromeOS. Those observations were supplied in the handoff and were not replayed on the device. [Firmware management parameters](https://www.chromium.org/chromium-os/fwmp/)
