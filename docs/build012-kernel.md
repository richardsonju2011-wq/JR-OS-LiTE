# Build 012 ? source-built ARM64 security kernel

Starting revision: 5e955faa4453cfcdbdb0a827e394d32080fd9608.
Source: ChromiumOS kernel 0e760c82fdf40d3162b8ddd15cb60a03f8b54c49 (6.6.141).
No Chromebook firmware, flags or storage are modified by these builds.

## Configuration and real build

kernel/build.sh fetches the exact source commit and invokes its documented
CHROMEOS_KERNEL_FAMILY=chromeos prepareconfig chromiumos-mediatek path. It resolves
base.config + arm64/common.config + chromiumos-mediatek.flavour.config using
olddefconfig with the selected LLVM toolchain, saves reference.config, merges
kernel/jr-debian.config, resolves again and checks the resulting settings.
The reviewed board profile chain overlay-skywalker ? baseboard-skywalker ?
chipset-mt8189 selects CHROMEOS_KERNEL_SPLITCONFIG=chromiumos-mediatek and ARM64;
the baseboard selects mediatek/mt8189-skywalker.yaml. kernel/board-reference.json
records the prior pinned overlay revision and file hashes. That overlay revision
is not asserted to be the exact stock package build.

This is a public supported flavor reconstruction, not an exact stock configuration:
package USE flags, official compiler and signing inputs remain unverified.

The script compiles Image, modules, the Obiwan base DT and both selected overlays.
A narrow source patch changes a JPEG regmap error-pointer argument to PTR_ERR
when calling dev_err_probe; it fixes a real clang type error without suppressing
the diagnostic or dropping the driver. Both encoder and decoder failure paths need the fix. A second narrow patch
explicitly encodes the VCP core index as uintptr_t for its pointer-valued
callback-data field; existing pre/post callbacks consume it as a core token.
Both patch hashes are recorded.
The keyboard and RT5682S/RT1019P overlay source bytes at the new commit match the
previously reviewed source hashes exactly. The final compose merges the freshly
built overlays, applies isolation after merging and checks the reported UFS
binding/disabled status at /soc/ufshci@112b0000 plus keyboard/audio link properties.

JR changes restore Yama, LoadPin with boot enforcement, SafeSetID, ChromiumOS LSM,
SELinux capability and dmesg restrictions; add AppArmor capability and forced
module-signature verification; retain memory hardening. The full Kconfig-resolved
reference/JR difference is saved rather than hiding compatibility changes.
QEMU virt/root/display transports are built in so the same kernel can boot and
be tested without an initrd or a LoadPin exception for switching filesystems.
Debug sections are compressed to bound disk usage; BTF is retained.
CFI and LTO are disabled in the resolved public reference and remain disabled;
this build does not claim those protections. WERROR is
disabled for the independent distro compiler, with warnings retained in logs.

## Keys and qualification limits

Kbuild generates an ephemeral development module-signing key in disposable CI.
modules_install strips and signs modules with that key; the public certificate
is built into that same kernel. Private keys are never cached or uploaded. Only compiler result cache data may
be reused, limited to 4 GiB; saving requires measured existing usage at most 4 GiB
so the combined size stays under the included 10 GB without changing quotas or spending. Build
trees, modules, boot images and signing keys are excluded.
This tests enforcement with a self-consistent module set; it is not the stock
trust root, production key custody, or firmware acceptance. Fresh generated keys
mean fresh CI kernels need not be byte-identical. Source revision, resolved
configs, toolchain, resource measurements and output hashes are recorded.
A reproducible release needs reviewed durable signing inputs/key management.

The LSM list retains the observed stock capabilities and includes AppArmor.
Only one major LSM can be active; SELinux precedes AppArmor in this candidate.
The candidate also retains the writable external ext4 root used by the prior
Debian candidate. It does not reproduce ChromeOS verified-root/dm-verity
integrity. LoadPin filesystem pinning and module signatures do not replace that
missing integrity chain. Production rootfs verification remains a qualification gap.

Compiled AppArmor is not an enforcing Debian AppArmor policy. Likewise an active
SELinux/SafeSetID/BPF/Landlock LSM without reviewed userspace policy/programs does
not establish stock-equivalent confinement. These differences stay unresolved;
no protection is silently disabled to obtain a desktop.

## Runtime tests

kernel/test-qemu.sh boots this newly compiled Image on virtual ARM64 hardware.
It uses a temporary copy of the pinned Debian rootfs with matching signed modules
and a VM-only login. The security check requires the observed stock LSMs, enforced
module signatures and restricted dmesg; loads a signed probe; rejects an unsigned
probe; rejects a signed probe from /run on a different filesystem; uses a direct mount(2) helper with a successful ordinary-mount control and
rejects a mount through a symlink; and rejects unprivileged kernel-log reads. It then runs the
existing actual native graphical desktop check. Results are not claimed until
these tests pass. Error output is retained for diagnosis.

kernel/compose.sh signs a FIT using public vboot development keys, verifies it,
composes/inspects a regular GPT file using the updated kernel/modules and preserved
rootfs archive, and boots the GPT rootfs in QEMU using the same compiled Image.
Snapshot mode and before/after hashes check candidate immutability. This does not
execute Depthcharge or the packaged FIT and cannot prove MT8189 hardware support.

The independent pinned Debian build continues to compare repeated rootfs archives
and test generic graphical startup. Android has no startup service and remains off.

## Reproduce without host installation

On an already provisioned Linux Docker host with enough free resources:

```sh
mkdir out
BASE=docker.io/library/debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/kernel/build.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/kernel/test-qemu.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/kernel/compose.sh
```

Dependencies are installed only in disposable containers. Compilation uses at most
four jobs, further limited by available CPUs/RAM, and checks available storage.
The ThinkPad remains a source/test machine. The workflow uploads only explicit
reports/configs/logs, never a kernel, module, private key or disk image. All build
outputs remain development candidates until firmware, policy, early isolation and
physical reviews pass. No Stable designation is authorized by virtual tests.
