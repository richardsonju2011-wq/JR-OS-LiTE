# Build 014 release qualification

Baseline: 82174bf. Virtual qualification passed at
`5708258ad34f7488331b502448cbe2eb53de3241` in
[run 46849338375](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46849338375).
Physical release remains unqualified. This is a fresh CI reproduction, not an
independent human security certification or vulnerability/penetration assessment.
The kernel/source/configuration and Debian snapshot inputs remain pinned as in
Build 013. Kernel component version stays 6.6.141-jr013+ to reproduce that kernel;
fresh signing keys mean the resulting Image is not expected to be byte-identical.
The first build-014 run uses a fresh compiler-cache namespace and fresh runner.

The audit found and hardens one compatibility-helper issue: a missing relative
mount source must not be reinterpreted underneath the worker's target cwd.
Relative bind/move paths now fail closed if opening the source fails; known
pseudo-filesystem labels remain supported. Unqualified unresolved relative
network/device source forms fail closed. Regression tests require a missing
caller-relative source to fail even when the target contains a same-named path,
and require a valid caller-relative bind to reach the correct inode. All kernel
protections and the previous no-symlink/readonly mask behavior remain enabled.
Thus this is a fresh reproduction plus a narrow audited helper correction,
not a claim that the entire Build 013 userspace is byte-for-byte unchanged.

The lifecycle audit also replaces systemctl start --wait in the session script:
that option waits for the app service to terminate, so a service restart can
trigger session cleanup. Openbox now owns session lifetime; JR service restarts
do not intentionally log the user out. Candidate copies stage the current session
script and user unit. Unit fixtures passed, and five actual VM service restarts
verified the integration at 5708258. The original rootfs archive remains unchanged.

## Observed results

| Check | Verified outcome |
| --- | --- |
| Fresh source build | No compiler-cache restore; pinned kernel rebuilt with fresh keys. Both resolved configs exactly match Build 013. |
| Baseline VM | Actual compiled Image reached graphical.target/logind/native JR window; mount/signature/LoadPin/symlink/dmesg controls passed. |
| Extended VM | 1024 MiB configured RAM, five explicit desktop restarts, 61 samples over 657.05 seconds, no unplanned desktop PID change. |
| Desktop memory | RSS 29,672 KiB throughout; guest MemAvailable minimum 805,676 KiB of MemTotal 926,464 KiB. Not total OS RSS or a leak-free guarantee. |
| Reboot/shutdown | Different kernel boot IDs, repeated controls/native window after reboot, normal poweroff and clean read-only e2fsck. No failed units after reboot. |
| Native installer | Review, bad-extension and existing-destination rejection passed. Deployed 64 MiB limit rejected the real candidate without output. |
| Standalone installer | Real 1,679,818,752-byte candidate copied through GUI; SHA-256/GPT matched; copy reached multi-user/logind in another VM. No user-provisioning or physical-install test. |
| DT/UFS/FIT/GPT | Fresh keyboard/audio/final DT checks passed for supplied SKU 0x20003 / FW_CONFIG 0x42400000; UFS 112b0000 disabled offline; developer-key signature and GPT startup passed. |
| Existing regressions | 79 Python tests per architecture, separate browser previews, repeated-rootfs byte match and generic-kernel native desktop passed. |

This idle observation follows five restarts. It does not cover long-duration
leaks, heavy workloads, suspend/resume, thermals or target power. No panic/Oops/
OOM/failed-service-start messages were found in the saved successful boot logs;
full service/hardware qualification is not inferred from that scan. The copied
image boots using the actual kernel directly and virtual DT. QEMU does not
execute the FIT through Depthcharge or test the real MT8189 board.

Build resources: four jobs, 15,176,960 KiB available RAM, 106,750,212 KiB free disk;
cold cache 4,321 misses and 110 within-build hits. Image SHA-256:
`d7512f1a028dae06f813e4c2042d3ef156c25d079f1efd27d3734df6f41ae8be`.
The preserved rootfs archive is unchanged. Fresh keys and generated disk
identities prevent a byte-identical complete image claim.

Evidence: [consolidated JSON](../hardware/build014-evidence/release-qualification.json),
[raw samples/reboot state](../hardware/build014-evidence/extended-guest.json),
[provenance](../hardware/build014-evidence/verification.json),
[reports prerelease](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-014-review).
Source-matched component/rootfs runs: 46849338120 and 46849338264. Browser previews,
native widgets, virtual OS boots and physical hardware remain separate scopes.

## Test plan and scope

1. Rebuild the matching systemd libraries and pinned ARM64 kernel; replay all
   existing mount/enforcement/native desktop tests in a 2048 MiB QEMU VM.
2. Compile/merge keyboard/audio overlays, disable and verify UFS at 112b0000,
   inspect the FIT signature and GPT, and boot the complete GPT root with the
   same compiled kernel. This is offline/virtual evidence, not firmware execution.
3. Boot a separate 1024 MiB VM from a disposable ext4 file. Restart the actual JR
   user service five times and verify new PIDs and a mapped native window. Collect
   61 memory samples across at least ten minutes, require no unplanned desktop
   PID changes and check essential system units and Android-off state throughout.
4. In that live VM, operate the real Tk installer review/create controls. Reject
   an invalid extension and an existing destination, copy the real GPT candidate
   into a new regular file and verify its SHA-256/layout. Only the Tk window
   handle is injected for automation; image IO and installer logic are not mocked.
   Separately require the deployed desktop's 64 MiB temporary-image limit to
   reject the real large candidate without creating output. Full candidate copy
   uses the standalone file-workspace GUI; this does not prove the deployed
   temporary-only launcher is ready to install an OS image.
5. Request a real guest reboot. Require a changed kernel boot ID, repeat security
   controls, verify the native desktop again, collect runtime prerequisite data
   and request normal poweroff. Check the filesystem offline without repairing it.
6. Extract the GUI-produced image and boot it in another VM using the actual
   candidate kernel; require multi-user/logind and unchanged snapshot-backed bytes.

The installer is a verified regular image-file copier. These tests cannot qualify
physical disk installation, partition migration or a Chromebook firmware boot.
Ten minutes is a bounded idle test, not long-duration/heavy-load/thermal or
physical stability qualification. Memory samples are observations, not invented
performance targets or proof that no leak can occur later.

## Security audit boundaries

Stock evidence consists of the supplied live diagnostics and a supported public
MediaTek config reconstruction. An exact stock merged config and full active
policy were not obtained. The consolidated JSON records actual config flags,
kernel controls, root mount, active LSMs/lockdown and remaining deployment gaps.
Compiled dm-verity/fs-verity/encryption support is not proof those mechanisms
protect the writable ext4 root or user data. Ephemeral module keys and public
vboot development keys are not a production trust/update chain. Userspace policy,
X11 session isolation, update/recovery, encrypted data, package maintenance,
firmware acceptance and early physical isolation remain separate reviews.

References: [ChromeOS security architecture](https://new.chromium.org/chromium-os/developer-library/reference/security/security-whitepaper/),
[verified-boot design](https://new.chromium.org/chromium-os/chromiumos-design-docs/verified-boot/).
These describe the architecture; they do not establish this unit's current policy.

## Stock comparison and remaining security differences

| Property | Supplied stock observation / architecture | JR observation and qualification limit |
| --- | --- | --- |
| LSMs | User summary: capability, landlock, yama, loadpin, safesetid, chromiumos, selinux, bpf; full policy not obtained. | VM exposes those plus lockdown. Names alone do not prove reviewed confinement; compiled AppArmor is not the active major LSM. |
| Kernel logs | dmesg_restrict=1 reported. | Unprivileged reads rejected in actual VM tests. |
| Modules | modules_disabled=0 reported; signature enforcement unreadable. | Signed probe loads/unloads, unsigned probe rejected. Stock signature/key equivalence unknown. |
| Lockdown | Stock value unreadable. | VM reports none [integrity] confidentiality. Do not infer stock was weaker. |
| CFI/LTO/RANDSTRUCT | Exact stock config unavailable. | Disabled in the public reference/JR resolved config; no exact stock equivalence claim. |
| Root trust | ChromeOS architecture includes verified boot; complete current unit chain/flags not qualified. Reported root mount was rw. | Writable ext4, developer-key FIT checks and ephemeral module keys do not recreate a reviewed OEM/verified-root/update chain. |
| User/session protection | Full stock policy/userdata/recovery state not obtained. | X11/Openbox and unreviewed confinement/encryption/update/recovery remain deployment gaps. Test autologin is VM-only. |
| Firmware | Post-reset normal firmware/devsw_boot=0 reported; USB/signed-only/FWMP inaccessible. | Acceptance unknown; historical flags/photos are not substituted. No probing retry. |

Stock provenance is the supplied round-1 summary, not a new direct hardware
session. Reconstructed public fragments are not the exact stock config. Compiled
integrity/encryption options are distinct from deployed protection. No security
score, full source vulnerability audit or stock-equivalence certification is made.

## Android prerequisites only

The VM records Binder/memfd/KVM/cgroup/namespace/seccomp config, device presence,
available runtime/compositor tools and whether an Android process is active.
It starts no Android service, installs no Android image and mounts no BinderFS.
An unavailable KVM device inside QEMU TCG does not establish target MT8189 support.
The current X11 session is not a Wayland compositor. Legacy Binder support does
not prove container isolation or complete Waydroid readiness.

References: [crosvm host requirements](https://www.crosvm.dev/book/running_crosvm/requirements.html),
[Waydroid kernel prerequisites](https://docs.waydro.id/debugging/getting-essential-information).

Observed: KVM, memfd, Binder IPC, namespaces and seccomp compile support; three
legacy Binder devices present. BinderFS and cgroup pids disabled. No crosvm,
Waydroid, LXC, Weston or Sway tools found; session is X11. No KVM device in TCG,
and no Android process active during stability/reboot checks. Prepared guests,
compositor/container support and actual target KVM/Mali remain unqualified.

## Reproduction

Run the Build 013 container sequence from a fresh output directory, followed by
`kernel/test-extended.sh`, or use the public ARM64 build-014 workflow. The sequence
is build-systemd.sh, build.sh, test-qemu.sh, compose.sh, test-extended.sh. Compiler
jobs stay bounded by RAM/CPU and at most four; VMs run sequentially with at most
2048 MiB each. Dependencies are installed only inside disposable CI containers.
The ThinkPad needs no new system installation. Only reports/configs/logs are
published; no kernels/modules, private signing keys, FIT payloads or disk images.
All Chromebook firmware/security/storage and all physical disks remain untouched.
Budget $0; Android off. No Stable or physical binary release is authorized.
