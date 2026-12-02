# Build 016: physical qualification audit

Baseline `df9caaaae432fc0fd264b5f1c6e26ee5d2b9768a` (Build 015).
No Chromebook trial, firmware query, setting change or physical-disk access was
performed. No physical boot binary is qualified or released. Android stays off.

## Evidence and reuse

`scripts/qualify_target.py` verifies 61 pinned baseline inputs, including all
existing kernel/Debian build files, desktop/installer code and relevant reports.
An input change invalidates reuse and requires review. Build 015's actual ARM64
kernel/native desktop, 2,485,125,120-byte GUI installation, cancellation/retry,
post-copy SHA-256, installed-disk desktop/reboot and shutdown/fsck are **reused**,
not reported as newly executed Build 016 boots. There is no changed OS payload
to justify repeating those expensive tests. New tests cover evidence tampering,
missing metadata, registered UFS hosts and bounded collector reads.

Pinned public kernel source excerpts and hashes are in
`hardware/build016-source/manifest.json`. Copyright and license notices are
preserved. These are targeted excerpts, not the entire DTS include closure or
an exact stock merged configuration. The revision is the compiled Build 015
source `0e760c82fdf40d3162b8ddd15cb60a03f8b54c49`.

## Target and compatibility

Reported target: Obiwan Rev 3, MT8189, ARM64, SKU 131075 (`0x20003`),
FW_CONFIG `0x42400000`. Post-reset observations are user summaries, not direct
running-DT or panel/SKU attestation. Build 008 boot flags/photos are historical.
The matching `google,obiwan` / `mediatek,mt8189` source and Build 015 final-DT
report select the standard keyboard and RT5682S/RT1019P overlays. Neither
touchscreen nor panel-follower overlay is selected by the recorded FW_CONFIG.

| Subsystem | Confirmed offline | Remaining physical/deployment evidence |
| --- | --- | --- |
| Internal display | Source eDP panel/DP endpoints; MediaTek DRM/DP, eDP panel and PHY enabled | Actual panel EDID, stable scanout, backlight, connector mapping; generic QEMU display is not target display |
| Keyboard/input | EC keyboard/SPI enabled; source-matched 106-cell standard keymap | Real scan matrix, modifiers, top-row, touchpad enumeration; no raw keystroke logging |
| USB boot/storage | MediaTek xHCI, USB mass storage, SCSI/sd and PHY support built in | Real port power, EC/type-C roles, device detection, sustained reads; firmware boot policy separate |
| Audio | `mt8189-nau8825.c` binds RT5682S; Makefile uses enabled MT8189_NAU8825 module. Enabled RT1015P driver binds RT1019P. Overlays/routing validated structurally | Module probing, physical codec/amplifier, mixer/UCM topology, microphone/headphone routing and low-volume speaker test; no known audio userspace qualification |
| GPU | Vendor `CONFIG_MALI=y`; DT uses MT8189 Mali/Valhall JM. `CONFIG_DRM_PANFROST` is disabled | Matched, legally redistributable vendor userspace/ABI or a separately reviewed open-driver stack. Debian Mesa package presence does not prove hardware acceleration |
| Battery/thermal | SBS battery, EC USB-PD charging, LVTS and CPU thermal enabled; DT critical trips present | Actual sensor/trip readings, charging and idle behavior, suspend/resume. Default CPU governor is performance; idle power/thermal suitability unmeasured. Never alter trips or run a stress test to discover limits |
| Auxiliary firmware | Source explicitly requests `mediatek/mt8189/scp.img` | Inventory and licensing of SCP/DSP and any required blobs, runtime loading; not supplied or assumed by this audit |
| Networking | Candidate deliberately disables PCIe alongside internal storage buses | PCIe Wi-Fi cannot work through a disabled controller. Bluetooth transport/firmware and alternative connectivity remain unqualified |

## UFS isolation

The reported internal storage host is `112b0000.ufshci`, driver `ufshcd-mtk`,
compatible `mediatek,mt8183-ufshci`. Its name does not imply the device is an
MT8183; this is the actual compatible binding reported for the MT8189 host.
Build 015's final isolated DT report has `/soc/ufshci@112b0000` disabled and
the same compatible. MMC at 11230000/11240000 and PCIe at 112f0000 are also
disabled. Hash-guarded evidence confirms that offline result is unchanged.

This does not prove which DT installed firmware will select, that firmware
avoids internal reads/writes before Linux, or that the candidate will expose no
internal controller on real hardware. Those gates remain pending. A live Linux
inventory alone cannot prove early firmware isolation.

## Production security requirements

| Requirement | Current evidence | Required closure |
| --- | --- | --- |
| OEM firmware trust/rollback | Offline FIT wrapper verifies with public developer keys | Current effective acceptance policy, applicable key/rollback constraints and exact firmware path; no bypass |
| Module trust and updates | Forced signatures, lockdown, positive/negative tests; transient development keys | Reviewed production key custody, rotation/revocation and signed package/update delivery; never publish/cache private keys |
| Root integrity | Writable plain ext4; dm-verity/fs-verity support compiled | Authenticated root and mutable-data design with verified boot chain, rollback/recovery design; compilation alone is insufficient |
| Confinement | Active LSMs and mount/LoadPin/signature/dmesg controls tested in QEMU | Reviewed deployed SELinux/SafeSetID/Landlock/BPF policies and coverage; exact stock config/policy remains unavailable; compiled AppArmor is not the active major LSM |
| Session/data security | X11/Openbox desktop tested; locked VM-only autologin fixture | Production first-user setup, lock-screen/session threat review, encrypted userdata/key management; VM autologin is not production provisioning |
| Package integrity | Custom systemd compatibility libraries tested and version matched | Maintainable authenticated package/update path, regression coverage and vulnerability triage; old snapshot pin is reproducibility input, not proof of current security patches |
| Peripheral/power safety | Kernel controls and source topology present | Actual target display/input/thermal/battery/audio/USB evidence and early isolation; no global security relaxation |

CFI/LTO/RANDSTRUCT stock equivalence is not claimed. The public MediaTek fragment
reference and JR config are known; the exact stock merged config is not.

## Existing firmware requirements, without changes

The supported candidate design is a ChromeOS-style GPT kernel partition with
verified-boot wrapper containing an ARM64 FIT plus the reviewed root partition.
QEMU loads the kernel directly; it never executes the installed Chromebook's
FIT-selection/verification path. The reported firmware IDs do not establish
binary equivalence to public HEAD source.

Current post-reset USB permission, signed-only setting and FWMP are unknown.
FWMP can affect external boot and developer-key acceptance. The developer menu
or a successful public-key signature check cannot settle effective permission.
An alternate-bootloader menu entry does not establish an installed compatible
payload; installation would change firmware and is outside this task.
If existing policy does not already accept the candidate, stop this boot path.
Do not run crossystem, flashrom, FWMP services, privileged retries or flag-setting
commands to resolve unknowns.

Official references: [Firmware management parameters](https://www.chromium.org/chromium-os/fwmp/)
and [developer-mode boot documentation](https://www.chromium.org/chromium-os/developer-library/guides/device/developer-mode/).
They describe mechanisms; their modification commands are not instructions to
execute. Existing restrictions remain intact.

## Conditional first-boot checklist and recovery

**Not authorized to execute now.** Every pretrial blocker above must be resolved
or explicitly qualified under a reviewed trial plan; obtain separate approval
for a specifically identified external-media write and physical trial. Never
select a disk by `/dev/sda` name or size alone. No raw disk-writing command is
provided in this build.

1. Establish exact live target/DT population, current permitted firmware path
   and early internal-storage isolation through authorized evidence. Stop if
   unknown or incompatible. Recheck reviewed image hashes and release gates.
2. Record a working stock boot and normal shutdown. Keep the existing firmware,
   settings and stock storage unchanged. Do not enter recovery/reinstall or
   choose a security-mode transition.
3. In a separately approved qualified external trial, keep Android and the
   installer off. Observe the first display, native desktop, keyboard and
   touchpad. Stop on blank/unstable display, abnormal heat, sound or power.
4. With a permitted existing shell in that candidate session, the future
   `python3 scripts/collect_live_hardware.py` emits bounded read-only metadata
   to stdout. It opens no `/dev` disks and invokes no external utilities. Review
   output before sharing. If a shell is unavailable, stop collection; do not
   enable one by changing security settings.
5. A registered UFS host or block ancestry through `112b0000.ufshci`, missing
   expected live-DT disabled status, or unexplained internal storage is a failed
   observation: shut down normally and investigate offline. Do not mount,
   unlock, inspect filesystem content, repair or install to that device.
6. Only after isolation review passes, check USB input and an approved external
   device, display/backlight, input mappings, read-only battery/temperature
   readings, conservative audio and GPU identity. Capture driver/firmware errors
   through already-authorized readable logs; no escalation, stress workload,
   thermal threshold changes or speculative firmware installation.
7. Record normal shutdown, remove external media after power-off and return to
   the existing internal stock boot. If that fails, stop and use device-specific
   support; do not Powerwash, reinstall ChromeOS, flash or erase storage. Actual
   destructive recovery would need a separate reviewed authorization.

Remaining physical evidence is precise: effective unchanged firmware acceptance;
live SKU/FW_CONFIG/DT population; earliest boot storage behavior; absence of the
internal UFS host and block descendants; actual display/input/USB/audio/GPU,
battery/thermal/charging and shutdown/resume behavior. None is inferred from VM
success. Software production-security gaps also remain and are not solved by
collecting hardware metadata.

## Verified Build 016 result

Source `3cfd0f5dbc5ace1912a0be9e0b37990333fb79f9` passed all five new
targeted tests on Linux (two evidence-gate tests and three synthetic collector
tests). [CI run 46908870807](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46908870807),
job 143558498959. Downloaded artifact 15619960394 SHA-256:
`1f33dcda2aaa169df3bd161ca9d3df2346b538baa9799a6dd70e5617d643f505`.
Its audit exactly matches the local audit, with 61 baseline input hashes
unchanged. See `hardware/build016-evidence/verification.json` and `audit.json`.
No new OS boot or hardware result is claimed. The workflow initially could not
be manually dispatched before branch registration (HTTP 404); a branch-specific
audit push workflow ran successfully. Build 016 excludes the unchanged generic
component/rootfs workflows to avoid unnecessary repeats; other branches retain
their prior validation triggers. Physical release remains blocked.
