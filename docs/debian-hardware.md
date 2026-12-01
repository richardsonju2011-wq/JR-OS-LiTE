# MT8189 hardware review

## Reference port

At commit `27ba99f3475e14cd7e5cff7388cdcbc0aea41ac2`, the MIT-licensed zoan37 port documents native Linux on a Lenovo IdeaPad Slim 3 Chromebook. It uses the same Skywalker/MT8189 family, but its specific model variant is Quigon even though its firmware can select a `google,obiwan` base device tree. The maintainer reports working graphics and display under a patched mainline kernel with Mesa and documents a separate ChromeOS 6.6 path. The board-specific audio, keyboard, panel, power, and boot behavior must be checked for the 100e Gen 5 Obiwan Rev 3. Build 005 references the notes and includes none of the port's code, firmware, or binary artifacts. [Port at reviewed revision](https://github.com/zoan37/lenovo-slim3-chromebook-omarchy/tree/27ba99f3475e14cd7e5cff7388cdcbc0aea41ac2) · [License](https://github.com/zoan37/lenovo-slim3-chromebook-omarchy/blob/27ba99f3475e14cd7e5cff7388cdcbc0aea41ac2/LICENSE)

## Kernel and FIT candidates

| Candidate | Evidence and remaining checks |
| --- | --- |
| ChromeOS 6.6 source | The prior pinned MediaTek sources include Obiwan base device trees and firmware-selected audio, keyboard and touchscreen overlays. Use the exact physical SKU/HWID and firmware configuration to choose a FIT configuration. |
| Public hexdump0815 vendor-kernel build | Downloaded and checked the 58,464,759-byte release archive against publisher SHA-256 `2c8d6354adae3ff2d11c98fb7bb015cdec12fcfd73c268e2306d4ff7ea26bc18`. It includes a 6.6.119 ARM64 Image, matching modules, and an Obiwan DTB reporting `google,obiwan` and `mediatek,mt8189`. The archive config enables USB storage, initrd, ext4, Binder, BinderFS, memfd and KVM. The publisher reports an Obiwan USB boot with an audio-driver crash and incorrect built-in keyboard behavior. The generic Obiwan DTB and report do not identify this Rev 3 machine, and the archive is not a vetted signed KERN-A/FIT for it. |
| Patched mainline | The Quigon reference is useful for MT8189 display, clocks, power, and Mesa/Panfrost bring-up. Its Quigon patch set and device tree need review against the exact 100e configuration. Use an audited matching kernel configuration and source license before repackaging. |

[Obiwan FIT configuration](https://chromium.googlesource.com/chromiumos/third_party/kernel/+/4e3f40946663203016c05594b3001fc50890be5b/arch/arm64/boot/dts/mediatek/mt8189-skywalker.yaml) · [Vendor-kernel release](https://github.com/hexdump0815/linux-chromeos-kernel/releases/tag/6.6.119-skw-150%2B)

## Firmware and external storage

The referenced port uses Depthcharge rather than PC UEFI. The prior handoff reports USB boot enabled on the 100e. Before a device trial, confirm which signing keys the unit already accepts and how it selects the exact FIT entry. A verified offline signature shows the kernel matches the supplied key. It does not establish firmware trust. Keep internal ChromeOS storage isolated from the earliest boot stage through shutdown and require separate approval for writing a physical USB device. No physical media or firmware was modified or tested. [Firmware management parameters](https://www.chromium.org/chromium-os/fwmp/)

## Android after desktop boot

Waydroid is available from Debian trixie-backports and runs a container. It requires Binder and memfd/ashmem, plus a Wayland session and appropriate container and graphics support. The initial Openbox/Xorg session does not meet the Wayland requirement. Keep its service out of the base image. crosvm uses a stronger VM boundary and can reuse JR's on-demand controller, but needs compatible userspace crosvm, working KVM at the target privilege level, and an appropriate guest image. `CONFIG_KVM=y` in a candidate .config establishes compilation intent only. Neither Android option was booted, and Mali acceleration remains unverified. [Debian Waydroid package](https://packages.debian.org/trixie-backports/waydroid) · [Waydroid kernel requirements](https://docs.waydro.id/debugging/getting-essential-information) · [crosvm requirements](https://crosvm.dev/book/running_crosvm/requirements.html)
