# Build 014 release qualification

Baseline: 82174bf. Results are pending until the new CI run completes.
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
script and user unit. Unit fixtures test lifetime/cleanup; real VM restarts must
still prove the full integration. The original rootfs archive remains unchanged.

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

## Android prerequisites only

The VM records Binder/memfd/KVM/cgroup/namespace/seccomp config, device presence,
available runtime/compositor tools and whether an Android process is active.
It starts no Android service, installs no Android image and mounts no BinderFS.
An unavailable KVM device inside QEMU TCG does not establish target MT8189 support.
The current X11 session is not a Wayland compositor. Legacy Binder support does
not prove container isolation or complete Waydroid readiness.

References: [crosvm host requirements](https://www.crosvm.dev/book/running_crosvm/requirements.html),
[Waydroid kernel prerequisites](https://docs.waydro.id/debugging/getting-essential-information).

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
