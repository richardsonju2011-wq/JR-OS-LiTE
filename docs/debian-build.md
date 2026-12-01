# Build 005 Debian ARM64

Build 005 pivots from Build 004 commit `64698037a15e1549499f3dba48dad5a3597afd06`. ChromiumOS build files remain available for history. The Debian image uses systemd, LightDM, Openbox, Xorg, and Debian's Python/Tk packages. The package list omits recommends and contains no Android images or hypervisor. The existing JR desktop, regular-file installer, image inspector, Android controller, and app shortcut code are copied verbatim into the root filesystem.

## Build and reproduce the root filesystem

Use an authorized ARM64 Linux build host with Docker, or the public ARM64 GitHub Actions job. The build works from a pinned Debian 13 slim OCI image and official precompiled packages from the signed 2026-11-30 Debian archives. Signature checks remain enabled. During assembly only, the explicitly dated historical snapshot ignores the freshness expiry. The runtime image restores the normal signed Debian mirrors so installed systems can receive updates.

From the JR checkout, use a fresh output directory.

```sh
mkdir -p out
base=docker.io/library/debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
docker run --rm --platform linux/arm64 \
  -v "$PWD:/input:ro" -v "$PWD/out:/out" \
  -e JR_DEBIAN_SNAPSHOT=20261130T000000Z \
  "$base" /bin/bash /input/debian/build-rootfs.sh
(cd out && sha256sum -c SHA256SUMS)
```

The output is `jr-os-lite-arm64.tar.gz`, `packages.tsv`, `package-source.txt`, and `SHA256SUMS`. The archive sorts entries and normalizes archive timestamps. Record the Git commit, OCI digest, snapshot date, package inventory and SHA-256 for each build. Independent byte-for-byte reproducibility has not yet been measured. The tarball contains no kernel and is not a signed boot image. It has a locked root account, no preconfigured desktop user, no remote login service, and no autologin. Supply an offline local account with its own credentials when staging a boot image.

[Debian Snapshot archive](https://snapshot.debian.org/) · [Debian Openbox package](https://packages.debian.org/trixie/openbox)

## Virtual boot

The CI smoke test extracts that rootfs into an ordinary ext4 image file and boots it from a QEMU virtual disk with a Debian generic ARM64 kernel and initramfs. It uses software emulation with no network and a test-only local autologin. It checks for an active JR systemd user unit and an X11 window titled JR OS Lite, then powers off. The temporary credentials and test systemd unit are absent from the published rootfs recipe.

```sh
docker run --rm --platform linux/arm64 \
  -v "$PWD:/input:ro" -v "$PWD/out:/out:ro" \
  "$base" /bin/bash /input/debian/test-qemu.sh
```

## Obiwan external image

The file-only composer requires a staged Debian tree with matching vendor kernel modules, an already signed and reviewed ARM64 kernel/FIT blob, and its verifying public key. A root argument relative to the selected kernel partition keeps the initial root mount tied to the same external disk. Review the initramfs and board device tree for internal-storage isolation before considering a boot. A board-specific first test should keep internal storage controllers unavailable to the candidate until isolation is established. Check actual firmware signing acceptance independently of the offline blob signature.

```sh
python3 -B scripts/debian_external.py --root /path/to/staged-root \
  --signed-kernel /path/to/reviewed-kern.bin --public-key /path/to/key.vbpubk \
  --output /path/to/new-candidate.img
```

The composer needs Debian `cgpt`, `vboot-kernel-utils`, and `e2fsprogs`. It accepts only a new regular image file and emits a GPT and SHA-256 report. The project has not obtained a qualifying signed kernel for the exact Rev 3 unit. Do not use the QEMU kernel on the Chromebook. See the [MT8189 hardware review](debian-hardware.md).
