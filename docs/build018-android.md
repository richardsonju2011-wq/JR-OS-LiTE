# Build 018: ARM64 Android integration and optimization

Baseline: `d04a167` (Build 017). Budget $0. Android remains opt-in;
no Chromebook, physical disk, firmware or security setting is accessed.
Physical boot binaries remain withheld. Build 019's desktop redesign is out
of scope. This document distinguishes an experiment that ran from a guest
that actually booted.

## Implemented changes

The native desktop reads a single build identity from `build_metadata.py` and
computes a deterministic fingerprint of its installed component sources. It
no longer contains the stale Build 010 label. Debian assembly, candidate
staging, kernel VM test staging and the retained ChromiumOS package all stage
the metadata module. The fingerprint identifies JR Python components, not the
whole OS image or a Git revision.

Android startup displays an indeterminate activity indicator and polls the
actual supervisor. The SDK backend reports elapsed time and only reports
guest readiness after `sys.boot_completed=1` and read-only checks confirm device
provisioning and first-user setup completed. crosvm monitor liveness is
explicitly described as unverified guest readiness. Subprocess failures appear
in the GUI, including the final bounded diagnostic text, rather than requiring
an invisible terminal. Error text is retained in a private temporary file.
Status queries still do not start Android or a resident daemon. Automatic
startup polling stops after readiness so it cannot swallow app-launch actions
or overwrite their feedback. Regression tests cover that observed race.

The existing x86-64 AOSP API35 profile and 2560 MiB allocation are preserved.
An optional `compact_display: true` profile selects a 320x480 software-rendered
display at 160 dpi and omits Vulkan initialization. This changes rendering
features, not SELinux, the host sandbox or guest signing policy. The default
profile is unchanged. No old Android release or falsely relabelled TV guest is
used to bypass the SDK's phone memory floor.

The real runtime tests now measure boot readiness separately from subsequent
app/probe checks, sample RSS during startup as well as after app launch, and
capture the actual native JR controls/Home page and Android Settings. They
wait for Activity Manager to confirm Settings has resumed; an Activity Manager
launch response alone is insufficient. Two start/stop cycles and the existing
Binder/memfd/SELinux/zero-resident-runtime checks remain required.

## Reproducible ARM64 guest and bounded boot attempt

`android/prepare-arm64.py` downloads the official AOSP **default** SDK ARM64
API35 revision 2 guest from Google's repository. It verifies the published
769,099,654-byte length and SHA-1, plus this build's independently recorded
SHA-256:

```
1e6ae4fca6449c07278a333311f0ef29c5101d1e3e18ba48fbe9bd2dc5006926
```

It streams download/extraction in 1 MiB buffers, extracts only selected guest
and license files under fresh regular workspace paths, rejects duplicates and
oversized contents, inventories each file, and records the supplied SDK
properties. It requires 10 GiB free. It is for an authorized disposable SDK
development environment under upstream distribution terms. Binaries are not
redistributed or installed in the JR rootfs.

This is a **ranchu SDK guest, not Cuttlefish**. Hashing its system/vendor images
does not produce a valid crosvm disk layout. `android/attempt-arm64.py` performs
a bounded 2 GiB/two-vCPU QEMU TCG attempt with this actual ARM64 kernel and
initramfs. It preserves guest enforcing parameters, no network or physical
devices, read-only container/source and original guest system/vendor images,
no-new-privileges and dropped host capabilities. Its report explicitly leaves
framework/app/sandbox qualification false without actual readiness evidence.
Container startup or a Linux serial banner alone never qualifies Android.

`android/probe-crosvm.py` exercises the real ARM64 packaged crosvm CLI and a
real invocation using JR's command builder. The qualification-only userspace
uses a dated Debian sid snapshot because trixie main lacks crosvm. It is never
mixed into the Debian 13 production rootfs. No `--disable-sandbox` fallback is
permitted. Help/argument parsing is distinct from a successfully jailed guest.

The free ARM64 runner reports no `/dev/kvm`. crosvm's documented Linux path
requires KVM; software emulation is investigated with QEMU, not presented as a
crosvm capability. The remaining target integration needs a same-build ARM64
Cuttlefish guest plus host package, reviewed guest disk/data/bootconfig assembly,
working ARM64 KVM, compatible jail/seccomp policy and display integration under
the actual JR kernel. A generic raw SDK disk must not be relabelled as assembled
Cuttlefish or a functional crosvm guest.

## Mali and rendering

MediaTek identifies Kompanio 540's GPU as Mali-G57 MC2. The preserved target DT
uses `mediatek,mt8189-mali`/`arm,mali-valhall-jm`; its vendor `CONFIG_MALI=y`
does not expose the same interface as a qualified DRM Panfrost stack. Mesa
documents G57 OpenGL ES 3.1 support, but that is not evidence that this board's
vendor kernel ABI, display integration, firmware and power management work with
Debian Mesa. No speculative Panthor swap, vendor blob or driver replacement is
made. G57's documented Mesa table does not list Vulkan support.

SwiftShader remains the development software-rendering path. Actual ARM64
software rendering and Mali acceleration remain unqualified until a complete
ARM64 guest/display path is observed. No target CPU, battery, thermal or
performance claims follow from hosted x86-64 measurements.

References:

- [Official SDK guest repository](https://dl.google.com/android/repository/sys-img/android/sys-img2-3.xml)
- [Matching Cuttlefish image/host package instructions](https://source.android.com/docs/devices/cuttlefish/get-started)
- [crosvm Linux KVM, namespace and seccomp requirements](https://crosvm.dev/book/running_crosvm/requirements.html)
- [MediaTek Kompanio 540 specifications](https://www.mediatek.com/products/laptops-and-tablets/kompanio/mediatek-kompanio-540)
- [Mesa Panfrost support table](https://docs.mesa3d.org/drivers/panfrost.html)

## Verification results

The native runtime/desktop source `fa7e04b` passed the complete matrix in
[run 46954341629](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46954341629),
jobs `143724263766` (baseline) and `143724263561` (compact). Both profiles passed
two actual boots, Settings resumed, Binder protocol 8, sealed memfd, BinderFS,
SELinux Enforcing and two complete stops. No Android runtime process, RSS or
CPU was observed before Start or in any stopped measurement window. The image
remains the dated API35 userdebug/test-key development image qualified in
Build 017, not a production-secure Android distribution.

| Measurement | Baseline first / second cycle | Compact first / second cycle |
| --- | ---: | ---: |
| Guest allocated RAM | 2560 / 2560 MiB | 2560 / 2560 MiB |
| Readiness, including automatic first-user provisioning | 25.75 / 22.49 s | 28.77 / 22.66 s |
| Maximum sampled startup aggregate RSS | 3,300,380 / 2,122,440 KiB | 3,186,024 / 1,939,440 KiB |
| Maximum sampled post-launch aggregate RSS | 3,319,656 / 2,626,692 KiB | 3,187,108 / 2,460,108 KiB |
| Maximum sampled post-launch aggregate PSS | 3,307,360 / 2,613,965 KiB | 3,174,407 / 2,447,015 KiB |
| Startup CPU, one core = 100% | 192.92 / 185.27% | 195.03 / 190.02% |
| Post-launch CPU, about 10 seconds, one core = 100% | 41.81 / 92.76% | 39.94 / 113.94% |
| Runtime RSS / CPU while stopped | 0 KiB / 0% | 0 KiB / 0% |

RSS sums can double-count shared pages; PSS is also recorded. Peaks are sampled,
not proven absolute maxima. These are short observations on separate shared CI
runners, not a randomized controlled benchmark. Compact post-launch RSS was
about 4.0% and 6.3% lower in these runs; CPU was not consistently lower and first
startup was slower. It stays optional. **The 1-2 GiB runtime target is not met:**
compact post-launch RSS remains about 3.04/2.35 GiB. No SDK memory safeguard,
guest security control or production kernel protection was disabled to hit a
number. `boot_seconds` includes later checks; use `boot_ready_seconds` for the
readiness observation, which still includes provisioning rather than just
kernel boot.

The same installed OS sources passed a fresh byte-identical Debian ARM64
rootfs repeat and native graphical boot in
[run 46954341607](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46954341607),
job `143724259523`. Rootfs SHA-256:

```
d90957cfd45c321eb828b4f17bfc01ff39b3eac0c829e5c4d9c35ec8c18c91fc
```

That VM uses the generic Debian ARM64 virtual-test kernel, not the target
MT8189/JR kernel. Native Tk tests and the complete 90-test component suite
passed on both architectures (one Windows-only skip per Linux job). The
large Build 015 installer and custom JR-kernel security evidence are inherited,
not unnecessarily rerun. Thirty installer, mount/security, kernel, overlay and
UFS-control source inputs match Build 017 byte-for-byte; only JR component
staging lists changed in the three kernel VM/image scripts. Source guards and
CI provenance are retained in `hardware/build018-evidence`.

The published `jr-desktop.png` is the actual Tk Home page on Debian 13 x86-64
under Xvfb during the Android integration test; `android-settings.png` is an
actual ADB capture from the x86-64 guest. They are not browser previews,
Chromebook photographs or ARM64 Android screenshots. The Home build label
matches the installed-component fingerprint `7b89646b3f9c`.

Initial unsuccessful attempts are retained in `attempts.json`, not counted as
successful Android boots. ARM64 completion and exact remaining requirements
are recorded with the final exploratory guest log and report.

The final ARM64 attempt at `4485097` completed in
[run 46955537172](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46955537172),
job `143728659285`. **Android boot did not pass.** Matching the observed generic
QEMU transport order places system/vendor on vda/vdb, private raw userdata on
vdc, and the GPT metadata volume at MMIO `a003c00.virtio_mmio`. Metadata uses a
64 MiB private disk, userdata a 2 GiB regular file with ext4 encryption/casefold
features. The original supplied kernel, ramdisk, system and vendor files remain
byte-identical after the attempt. Runtime data volumes are fresh/ephemeral test
state, not a byte-reproducibility claim or a physical image.

This fixes the observed first-stage metadata and raw-vdc layout failures.
Actual second-stage init, SELinux's enforcing transition and successful APEX
activation are in the serial log. SurfaceFlinger then repeatedly receives
SIGABRT and init restarts Zygote before boot completion. Goldfish-logcat also
repeatedly exits. The 180-second bound terminates the VM; there is no verified
`sys.boot_completed`, app launch or Android display. Ranchu-specific display
transport/HAL integration is a remaining platform mismatch, but the exact
SurfaceFlinger abort cause has not been proven from the retained serial log.
No permissive policy, encryption bypass or service-disable workaround is used.
The supplied SDK kernel itself logs an unsigned-module verification failure;
this development guest is not JR's preserved kernel or a production security
qualification. Its software keystore also reports a rollback-resistance
fallback; no production hardware-backed key assurance is claimed.

The actual ARM64 crosvm executable from the qualification snapshot accepts
`--help`, `run --help` and JR's real command arguments, then exits with
`no enabled hypervisor`. Its runner probe confirms `/dev/kvm` absent. This
validates binary loading/CLI compatibility, **not** successful minijail/seccomp
execution or a guest. JR's controller never passes `--disable-sandbox`.
The SDK ranchu layout experiment is separate from the
still-unqualified Cuttlefish assembly/controller integration.

## Reproduce without physical devices

Run `.github/workflows/android.yml` on an authorized public hosted x86-64 runner
with preexisting SDK licenses; its baseline/compact matrix uses the pinned
Debian 13 container and existing KVM permissions passed only into the temporary
container. Run `.github/workflows/android-arm64.yml` for pinned guest preparation,
the bounded ARM64 TCG attempt and separate real crosvm binary/CLI probe. Neither
workflow publishes guest binaries or exposes physical disks. The ARM64 workflow
finishing successfully means the experiment and report completed; consult
`android_boot_verified`, which remains false without actual boot evidence.

No free authorized ARM64 KVM host is established. The public Cuttlefish REST
artifact lookup tried during this build returned HTTP 404; that is not proof
that the documented public CI artifacts do not exist. On a suitable authorized
host, obtain the ARM64 image ZIP and `cvd-host_package.tar.gz` from the same
explicit AOSP CI build ID, verify and retain their hashes, and use the official
assembler. Then qualify encrypted writable data, minijail/seccomp, the JR
kernel and a Wayland/display bridge before integrating that assembled guest
into the native controller. Do not pass Cuttlefish composite disks to JR's raw
read-only disk interface or relax the sandbox to force an unsupported image
through it.
