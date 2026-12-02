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
trees, modules, boot images and signing keys are excluded. Caches are ref-scoped:
initial review-tag builds did not share them. Future retries run on stable
build-012; only a review tag matching the tested commit is eligible for report
publication. No cache speedup is inferred from a successful cache action alone.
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

### Observed checkpoint: source 3d8fe80

Run [46793315437](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46793315437)
compiled `6.6.141-jr012+` Image/modules/base DTB and both selected DTBOs.
The resolved config passes the required-setting, reviewed-reference and observed
stock-LSM compiled-support checks. This restores compiled capabilities absent
from the previous vendor candidate; it does not establish their runtime policy.
The configuration and evidence are in [build012-evidence](../hardware/build012-evidence/verification.json).

The compiled kernel booted QEMU, mounted ext4 and ran `/sbin/init`. Startup then
failed before the security test service or graphical session:

```text
Chromium OS LSM: sb_mount Mount path with symlinks prohibited obj="/sys"
systemd[1]: Failed to mount sysfs ... Too many levels of symbolic links
Chromium OS LSM: sb_mount Mount path with symlinks prohibited obj="/sys/kernel/security"
Failed to mount early API filesystems.
systemd[1]: Freezing execution.
```

The [pinned kernel LSM](https://chromium.googlesource.com/chromiumos/third_party/kernel/+/0e760c82fdf40d3162b8ddd15cb60a03f8b54c49/security/chromiumos/lsm.c)
rejects a mount path with nonzero symlink count. Systemd's
[v257.13 mount_fd](https://github.com/systemd/systemd/blob/v257.13/src/basic/mountpoint-util.c#L634)
opens the destination with `O_PATH|O_NOFOLLOW` and mounts through its proc-fd
path. That pins the destination against races but introduces a magic symlink
which this kernel restriction rejects. The inspected source file SHA-256 is
`0d72d5fb29403f264b6d4ebd6ae890a2bc87857a8d5aa25f30073d1d898ea0de`.
Current upstream retains the proc-fd method; merely upgrading systemd is not an
established fix. The serial failure and source mechanism support this diagnosis;
no exact stock systemd/config equivalence is claimed.

This is a real integration blocker. Disabling the LSM option loses a reviewed
reference protection; replacing pinned-FD mounts with ordinary path mounts can
introduce races. Neither is accepted. A compatibility implementation must preserve
both properties and pass ordinary-directory, ordinary-symlink, proc-fd, file-bind
and concurrent rename/mount tests before deploying a patched init stack. Do not
work around this by pre-mounting a few API filesystems and claiming full systemd
compatibility: later namespace/bind mounts use the same mechanism.

The workflow correctly failed after its timeout. Runtime enforcement probes and
new-kernel desktop were **not reached**. Fresh FIT/GPT validation and successful
report release were skipped. Earlier FIT/GPT results remain historical and do not
cover this kernel. Selected failed-run reports are committed as evidence only.

Independent run 46793315249 verified byte-identical rootfs repeats and native JR
desktop startup with the generic Debian kernel. Component run 46793315317 passed
73 Python tests on each of ARM64 and x86-64, including native GUI and disposable
installer copying; browser checks remain a separate preview test. These passes
do not qualify this new kernel. No physical boot was attempted or binary released.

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
