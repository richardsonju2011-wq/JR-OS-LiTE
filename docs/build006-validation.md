# Build 006 external boot validation

Build 006 continues from `b7c4be14a3b695b16973cc5a2c47eb36b2cb35dd`. The Build 005 rootfs is fetched from its published release and checked against SHA-256 `19efaf9f3a5833adbe6965b0806c5701f50eee9bd65d77baf58348ce9dd98bb4`. Its archive remains intact. The staged candidate adds the matching vendor kernel modules.

## Candidate preparation

The workflow `fit.yml` uses a pinned Debian ARM64 OCI base. It installs Debian build tools, downloads the kernel archive from the public `6.6.119-skw-150+` release, verifies the published digest, and selects the `google,obiwan` base device tree. The vendor documentation identifies its source as ChromeOS `a173fb671d8a9e108e106507a0620ce04cd0648d` on `release-R150-16700.B-chromeos-6.6`, together with its configuration and build patches. Review those sources before redistributing the vendor binary. [Vendor build recipe](https://github.com/hexdump0815/linux-chromeos-kernel/blob/24f7da8/readme.skw) · [Vendor release](https://github.com/hexdump0815/linux-chromeos-kernel/releases/tag/6.6.119-skw-150%2B)

The isolation script disables MMC, UFS and PCI host controllers in a DTB copy, then reads back their status. USB and thermal nodes remain outside that edit. PCI Wi-Fi and card slots may be unavailable during this isolation trial. The signed FIT contains the isolated DTB and LZ4 kernel. Debian vboot developer keys sign the kernel partition, and `vbutil_kernel --verify` checks the resulting signature against the bundled public key. Public developer keys permit reproducible experimental signing but do not establish authorship or trust by the Chromebook.

The disk composer creates a new regular GPT file with KERN-A in partition 2 and ROOT-A in partition 3, a kernel-relative root command line, and an ext4 root filesystem. It checks both GPT copies and produces image and FIT checksums. Use a fresh output folder with enough space for approximately 4 GB of staging.

```sh
base=docker.io/library/debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
mkdir out-build006
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out-build006:/out" \
  "$base" /bin/bash /input/debian/build-fit.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out-build006:/out" \
  "$base" /bin/bash /input/debian/compose-candidate.sh
```

Review `isolation.json`, `signature-check.txt`, `fit-inventory.txt`, `candidate-report.json`, `FIT-SHA256SUMS`, and `IMAGE-SHA256SUMS` together. These are offline preparation results.

## Current hardware gates

1. Collect the existing policy and identity in an already authorized ChromeOS shell using `sh scripts/collect_boot_policy.sh`. The script queries HWID, firmware versions, developer mode, external boot and official-only restrictions, base DT compatibility, and model/SKU where available. It contains read operations only. No target is connected to this development environment, so these values remain unknown beyond the previous handoff.
2. Match the unit's SKU, panel, audio, touchpad and firmware configuration to the correct DT and FIT. The generic base DT does not encode the complete Rev 3 configuration. The maintainer reported an audio startup crash and keyboard issues for this vendor build. The exact unit needs independent tests.
3. Review kernel hardening before a device trial. The vendor configuration disables AppArmor, LoadPin, Yama, and ChromiumOS-specific security modules. This candidate therefore does not satisfy the project's preserved-security acceptance requirement. Qualify a reviewed kernel configuration instead of altering device security settings.
4. Verify the firmware already accepts the signing key and external boot mode. Offline signature validity is independent of firmware acceptance. Official-only or developer-key restrictions may reject these developer keys. Keep the existing firmware settings.
5. Inspect the complete FIT as consumed by the actual Depthcharge revision. Confirm it boots the isolated DT and does not add or select a different storage overlay. Disabling nodes in an offline DT proves the file edit only. Verify that internal block devices are absent in the resulting Linux device tree and `/sys/block` before allowing any storage-related action.
6. Physical USB writing requires separate approval. Until signing acceptance, kernel hardening, exact DT selection and isolation are verified, the file remains an unbooted research candidate.

[Existing firmware policy](https://www.chromium.org/chromium-os/fwmp/) · [Depthcharge FIT selection](https://chromium.googlesource.com/chromiumos/platform/depthcharge/+/83a0588fb405ecc6e24ac99a917f1b212860e733/src/boot/fit.c)

## QEMU scope

QEMU's `virt` machine does not emulate MT8189 or Depthcharge. The candidate-disk test attaches the complete GPT file with snapshot writes, then directly boots a Debian generic ARM64 kernel and initramfs with the UUID of ROOT-A. It verifies the real Debian root reaches multi-user startup and that the source disk hash stays intact. This exercises partition layout and userspace on the complete disk. The vendor FIT, Mali display, firmware trust and physical storage isolation still require the target.

The separate desktop smoke test continues to validate the JR systemd service and visible X11 window. The rootfs comparison script identifies differing archive members between repeated builds with identical package inventories, so remaining nondeterminism can be fixed from evidence.

The member comparison identified the generated D-Bus machine ID as the sole difference in the observed repeat build. Build 006 links it to the empty systemd machine-ID template so a fresh identity is established at boot. This correction applies to new rootfs builds. The external candidate continues to consume the preserved Build 005 release. The GPT/ext4 composer still uses generated filesystem and partition identities, so its output is recorded by per-build checksum.

At `7d2095e6c670dabb255202f33d6822224f4e35c0`, the corrected GPT candidate reached Debian multi-user startup under the generic QEMU kernel. The source disk's SHA-256 stayed unchanged. The independent rootfs build at `714031b09bb1883f9308288205ebd9b7386e37e6` matched byte for byte across two builds and passed its desktop boot test. [Complete-disk test](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46718735832) · [Repeat-build and desktop validation](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46718628712)
