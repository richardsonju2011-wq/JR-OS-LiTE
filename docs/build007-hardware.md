# Build 007 physical boot readiness

Build 007 continues from `11c7972fe24fcd8f4950491852a9f9032259801d`. The target is the Lenovo Chromebook 100e Gen 5 MTK, Skywalker / Obiwan Rev 3. Its exact SKU, HWID, current firmware restrictions and FW_CONFIG have not been collected. Every hardware release review in `hardware/build007-readiness.json` therefore starts pending.

## Collect the current baseline

In an already authorized ChromeOS shell, run `sh scripts/collect_boot_policy.sh` and retain its output. The current replacement collector reads procfs/sysfs metadata only. Earlier utility-based queries were retired after reported indirect probing in Guest Mode. Firmware values must remain unknown when unavailable. Missing commands or denied reads leave evidence missing. Keep the environment's existing permissions.

The useful evidence is HWID, firmware and read-only firmware versions, reported board ID, model and SKU, running DT model/compatibility, developer boot state, external USB flag, official-only restriction, FWMP flags and any developer-key hash restriction. Collect the unit's firmware configuration and running tree through an available read-only interface too. A reported Rev 3 is insufficient to choose the audio, panel and input overlays.

## Exact DT and FIT review

The vendor build recipe identifies kernel source `a173fb671d8a9e108e106507a0620ce04cd0648d` on `release-R150-16700.B-chromeos-6.6`. Its `mt8189-skywalker.yaml` has SHA-256 `5a8c932c5590191774640bcc396e5968f7c7e6ccd010a0f5f2cadc9cc8ea3cab`. The Obiwan section selects the base DTB and these firmware configuration overlays.

| Overlay | FW_CONFIG mask | Required value |
| --- | --- | --- |
| Touchscreen | 0x1 | 0x1 |
| Panel follower | 0x8 | 0x8 |
| Keyboard without backlight | 0x2 | 0x0 |
| Keyboard with backlight | 0x2 | 0x2 |
| RT5682I with RT1019P audio | 0xFC00000 | 0x2800000 |
| RT5682S with RT1019P audio | 0xFC00000 | 0x2400000 |

Use the actual field values to review each overlay where `(fw_config & mask) == value`. Confirm the kernel, base DT and overlays come from matching source revisions and use the DT property bindings from that revision. The current research FIT supplies one isolated base DT and does not establish that every required peripheral overlay is present. Depthcharge's selection also depends on its actual firmware implementation and board data. [Vendor source FIT configuration](https://chromium.googlesource.com/chromiumos/third_party/kernel/+/a173fb671d8a9e108e106507a0620ce04cd0648d/arch/arm64/boot/dts/mediatek/mt8189-skywalker.yaml) · [Reviewed Depthcharge FIT logic](https://chromium.googlesource.com/chromiumos/platform/depthcharge/+/83a0588fb405ecc6e24ac99a917f1b212860e733/src/boot/fit.c)

## Kernel source and security

The kernel archive's configuration exactly matched the published `config.skw-6.6.119-skw-150+` file at vendor repository commit `24f7da8`. Both have SHA-256 `f9e6cb776b5c5963890406539d8ab0816a7abba646ee2938b20f4fb2f3e17f3b`. The published build recipe references ChromeOS source, configuration fragments and a compilation patch. This establishes provenance for review, while reproducible reconstruction of the supplied kernel binary remains unverified. [Vendor configuration](https://github.com/hexdump0815/linux-chromeos-kernel/blob/24f7da8/config.skw-6.6.119-skw-150%2B) · [Build recipe](https://github.com/hexdump0815/linux-chromeos-kernel/blob/24f7da8/readme.skw)

Run `python3 -B scripts/review_kernel.py path/to/config` to create a config hash and explicit enabled, disabled and unknown settings. The observed vendor config enables strict kernel/module RWX, address randomization, hardened usercopy, FORTIFY and strong stack protection. It disables module signatures, dmesg restrictions, AppArmor, Yama, LoadPin and ChromeOS LSM support. Compare these with the collected current baseline and the Debian security design. Rebuilding with a reviewed configuration is necessary before accepting this candidate. An LSM named in `CONFIG_LSM` is not evidence that the LSM was compiled or is enforcing a policy.

## Signing policy

The offline vboot signature check proves consistency with the bundled public developer key. FWMP flag 0x10 imposes official-only signing and 0x20 restricts the developer kernel key hash. Flag 0x01 disables developer boot. USB enablement alone cannot establish compatibility. The FWMP developer-key field uses the kernel key data hash, which differs from the SHA-256 of the public-key file recorded in the candidate report. Verify the expected keyblock/key data and existing restrictions together. Leave the firmware policy intact. [FWMP definitions and read getter](https://www.chromium.org/chromium-os/fwmp/)

## Storage isolation

The candidate DT disables both MMC controllers, UFS and the PCI host. The isolation tests read these values back from compiled DTBs and preserve USB, pin-control, shared config and thermal nodes. This intentionally removes PCI Wi-Fi from the initial isolation candidate. Review that consequence when choosing a later peripheral-test configuration.

Before a physical trial, review the final DT after every overlay and the boot initramfs. Match all internal storage controllers against the unit's actual bus topology and confirm that the kernel cannot enumerate them. The kernel-relative root argument identifies the external partition but does not hide other drives.

After an approved boot, collect `python3 -B scripts/hardware_report.py` in the external Linux session. Check device-tree compatibility, root major/minor, all physical block devices and their USB ancestry. Unexpected non-USB storage is an isolation failure requiring shutdown and investigation. A root mount marked read-only or a removable-device flag alone is insufficient. This inventory sees the current Linux state and cannot prove what firmware or earlier boot stages did. Keep an independent review of the early path.

## Peripheral diagnostics

The inventory reads sysfs/procfs metadata. It opens no input-event, block, audio or DRM device. It avoids network credentials, wireless addresses, machine IDs and hardware serials. It starts no Android runtime. Run it on the stock baseline where available and on the eventual external session, then compare the evidence.

| Subsystem | Inventory | Functional validation after boot authorization |
| --- | --- | --- |
| Display | Connected DRM connectors and advertised modes | Verify native resolution, panel brightness, lid behavior and external display independently |
| GPU | Render node driver | Use an available GL/EGL information tool and a bounded rendering test; record software rendering explicitly |
| Wi-Fi | Interface driver, wireless flag and link state | The isolation candidate disables PCI Wi-Fi. Qualify it only after the storage gate can isolate storage independently |
| Bluetooth | HCI adapter and driver | Pair a test device through the ordinary desktop UI and check connect/disconnect after the isolation review |
| Audio | ALSA card inventory | Confirm codec and exact board overlay before a low-volume speaker/headphone test. Vendor reports include a startup crash |
| Keyboard | Input-device names | Check each key and top row in a local test window. Save no keystroke logs or passwords |
| Touchpad | Input-device names | Check pointer, click, palm rejection and gestures. Read no raw event stream during baseline collection |
| Battery/thermal | Battery state, voltage/current/energy and thermal readings | Compare charge/discharge and temperature with the stock baseline. Preserve thermal limits; do suspend testing only after the basic session is stable |

An enumerated device is not a functional pass. Document the actual observer, configuration, result and error for each check. The earlier QEMU tests cover Debian userspace and generic virtual hardware only.

## Release decision

The readiness manifest references reviewed evidence by relative path and SHA-256. Keep target reports in a task-specific review directory with appropriate privacy handling. Set a check to `verified` only after its real evaluation. Use an evidence object containing `path` and `sha256`. `python3 -B scripts/check_readiness.py hardware/build007-readiness.json` returns exit 2 for pending or incomplete reviews. It checks evidence integrity and does not confer permission for physical writes.

At present, exact SKU, FIT overlays, kernel security/source qualification, current firmware key policy, physical storage isolation and hardware diagnostics remain unresolved. The external USB binary is withheld. The existing reproducible Debian rootfs and preparation reports remain available, and the development budget remains $0.
