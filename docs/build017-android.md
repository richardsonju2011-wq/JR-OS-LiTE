# Build 017: on-demand Android integration

Baseline: Build 016 `b6f17a0`. Android remains disabled at OS startup. No
Chromebook firmware, security setting or storage is accessed or changed.
Physical boot binaries remain withheld. Budget: $0.

## Architecture decision

| Runtime | Fit for Debian ARM64/MT8189 | Decision |
| --- | --- | --- |
| Waydroid | ARM64 containers can avoid KVM and have low VM overhead. Shares the host kernel and needs reviewed Binder/device/mount/confinement integration. Current desktop is X11; Wayland/compositor path and Mali ABI are not qualified | Not enabled by this build; no privileged container or host protection relaxation |
| crosvm with Cuttlefish/AOSP | ARM64 VM boundary avoids sharing host Binder/Android services. Needs accessible ARM64 KVM, correctly assembled guest/data disks, host tools and a qualified display path | Preferred target architecture; existing explicit crosvm profile path retained. Not a booted guest or deployment claim |
| Android Emulator with official AOSP default image | Supported development virtual platform on available x86-64 Linux; can exercise real JR controls, readiness, app launch and teardown | Implemented **development backend**, not an ARM64 or MT8189 runtime substitute |
| redroid | Multi-architecture Android containers; upstream quick start uses privileged containers and host Binder integration | Not selected under the current host-security constraints; no proprietary native-translation package added |

Official references: [Waydroid requirements](https://docs.waydro.id/debugging/getting-essential-information),
[Waydroid desktop setup](https://docs.waydro.id/usage/install-on-desktops),
[crosvm requirements](https://crosvm.dev/book/running_crosvm/requirements.html),
[Cuttlefish](https://source.android.com/docs/devices/cuttlefish/get-started),
[Android Emulator](https://developer.android.com/studio/run/emulator-commandline),
[redroid upstream](https://github.com/remote-android/redroid-doc).

The official SDK repository examined during this build publishes Linux emulator
archives for x64, not Linux aarch64. macOS aarch64 archives do not run on Debian
ARM64. The free ARM64 runner probe reports `/dev/kvm` absent (FileNotFoundError);
this blocks crosvm/Cuttlefish on that runner. It says nothing about the actual
Chromebook's KVM availability, boot exception level or firmware permission.

## Binder, BinderFS and memory

The preserved JR configuration has `CONFIG_ANDROID_BINDER_IPC=y`, static
`binder,hwbinder,vndbinder`, `CONFIG_MEMFD_CREATE=y` and `CONFIG_KVM=y`.
`CONFIG_ANDROID_BINDERFS` and `CONFIG_CGROUP_PIDS` are disabled. Earlier same-kernel
QEMU observations confirmed the three static Binder nodes but no KVM device.
BinderFS permits private Binder instances; lack of BinderFS does not by itself
prove every static-device container setup impossible. A container design would
need a separate security review, including shared Binder isolation and resource
controls. No host BinderFS mount or kernel/module alteration is performed here.

The selected VM approach needs Binder/memfd in the **Android guest**, not host
Binder passthrough. The real-guest test opens its Binder device and checks
`BINDER_VERSION`, creates/seals a memfd and verifies sealed writes fail. It
records whether `/dev/binderfs` is observed as BinderFS; an absent mount is not
interpreted as proof that the guest kernel lacks compiled BinderFS support.
[Kernel BinderFS documentation](https://docs.kernel.org/admin-guide/binderfs.html).

## Implemented controls

`scripts/android_emulator.py` is a foreground supervisor, started only after an
explicit user action. It checks available memory for a 2560 MiB development
guest plus 768 MiB host reserve, caps the guest at one/two CPUs, rejects port conflicts and uses an owner-only
runtime directory with a local control socket. It owns a private loopback ADB
server on port 5038 and guest transport `127.0.0.1:5555`; it does not take over
the normal ADB server on 5037. Querying an absent session creates no directory
or process. Guest readiness requires Android's actual `sys.boot_completed=1`.

The native JR Android page supports Start, Stop, status and an Android Settings
shortcut. App launch uses the actual ADB shell protocol and checks Activity
Manager's success response. `debian/jr-android.desktop` adds an Android
application entry opening the controls, without starting a guest.

An optional user-owned `~/.config/jr-os-lite/android.json` is read at desktop
startup. Reading it does not start Android. Alternatively pass
`desktop.py --android-profile PATH`; the development example is
`debian/android-emulator-profile.example.json`. SDK/AVD paths must be explicitly
provisioned in an authorized environment. There is no automatic SDK/image
download, Android service enablement, login-triggered start or implicit guest
launch from an app shortcut. The existing crosvm schema remains the default.

Stop waits for the owned monitor/server to exit and releases their process
groups. It is not a claim of Android app-data durability or a hardware recovery
procedure. Disk images may remain stored while stopped; the zero-resource goal
concerns resident runtime processes, CPU and RAM, not disk space.

## Actual test method and scope

The workflow provisions `system-images;android-35;default;x86_64` from the
official SDK repository, records source.properties and streamed SHA-256 hashes,
and rejects a non-default image tag. The test checks that Google Play Services
is absent. No SDK image, AVD data, ADB private key or guest binary is uploaded.
Upstream SDK distribution terms remain applicable; packages are used on an
ephemeral CI runner and are not relicensed as JR software.

The runtime test uses a pinned Debian 13 amd64 container, signed snapshot
packages, a read-only root and SDK mount, no external network, no capabilities,
no-new-privileges and explicit process/RAM/CPU limits. IPv6 loopback is enabled
only inside that temporary network namespace for SDK internal modem IPC; it
adds no external route and changes no host network setting. KVM device access and its
supplementary group are assigned only to the non-root test process inside the
container. Host device modes and group membership are not changed. No physical
disk or USB device is exposed. The kernel underneath this userspace is the CI
host kernel, **not JR's ARM64 kernel**.

Real JR Tk controls under Xvfb must explicitly start Android, wait for boot,
launch Settings and confirm it is the resumed activity, capture an actual guest
screenshot, verify SELinux remains Enforcing and run the Binder/memfd probe.
Two start/stop cycles test on-demand restart and teardown. Running and stopped
CPU/RSS windows are measured from Linux process counters. Aggregate RSS can
double-count shared pages; CPU percentage uses one core as 100%. Stopped
measurements exclude the resident JR desktop and include the managed Android
monitor, ADB server and detached SDK helpers in the dedicated container. Host
page cache and stored images are not resident runtime processes. Loopback ADB
is not a multiuser access-control boundary; production needs reviewed
user-isolated IPC/network design.

The real test passed at source `3ec7a169550d5a3cb9623c676538c49e4bbc0ada`.
Synthetic controller tests are not Android boot evidence. Build 015
installer integrity/lifecycle tests are preserved; changed desktop packaging is
also checked by fresh ARM64 Debian rootfs/native-desktop and component jobs.

## Graphics and remaining target requirements

The development backend uses SwiftShader software rendering. It does not prove
Mali acceleration, zero-copy buffers or target battery/thermal suitability. The
candidate uses a vendor Mali kernel driver, while Debian Mesa compatibility is
unqualified. JR's X11 session also needs a reviewed compositor/guest-display
integration for crosvm/Wayland. No security flag, module policy, SELinux setting
or ChromiumOS mount restriction is disabled to make Android start.

Before claiming ARM64 integration, obtain an authorized ARM64 Linux host with
working KVM (EL2 exposure and permissions), a same-build legitimate ARM64 AOSP
Cuttlefish image plus host tooling, reviewed writable guest-data assembly,
display/input integration, sandbox/seccomp compatibility with JR protections,
and the same boot/app/resource/stop tests on the actual JR kernel. Physical
MT8189 use additionally retains all Build 016 firmware, UFS isolation, peripheral
and production-security gates. No free authorized ARM64 KVM host is established
by this build's runner probe; no service is purchased or account created.

## Verified results and limitations

[Android run 46915934487](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46915934487)
passed both complete start/stop cycles using actual JR Tk widgets, Android boot
completion, Settings resumed in Activity Manager and visually inspected guest
PNG captures. Guest Binder ioctl protocol was 8, BinderFS was mounted and sealed
memfd operations passed. SELinux stayed Enforcing; Google Play Services was absent.

| Measurement | First cycle | Second cycle |
| --- | ---: | ---: |
| Maximum sampled aggregate runtime RSS | 3,321,736 KiB (3.17 GiB) | 2,626,096 KiB (2.50 GiB) |
| CPU, one core = 100%, about 10 seconds post-launch | 47.62% | 90.25% |
| Stopped SDK/runtime processes | 0 | 0 |
| Stopped aggregate RSS / CPU over about 10 seconds | 0 KiB / 0% | 0 KiB / 0% |

Before the first Start action there were also zero runtime processes/RSS.
Guest allocation was 2560 MiB; Android reported MemTotal 2,532,892 KiB. The SDK
silently raised both API36 and API35 2048 MiB requests to 2560 MiB; that failed
the earlier cap test, so the supervisor now requests/checks the full allocation
plus host reserve in advance. The unchanged crosvm controller retains its
512-2048 MiB resource range. This is not a low-RAM target benchmark.
The JSON field `boot_seconds` includes app/probe checks after boot readiness;
it must not be interpreted as a pure Android boot-time measurement.

Emulator version: 37.3.10.0, build 16970787. The official AOSP guest fingerprint
is `Android/sdk_phone64_x86_64/emu64x:15/AE3A.240806.019/12368160:userdebug/test-keys`,
with guest kernel 6.6.30-android15-8. This is a dated development/test-key image;
SELinux Enforcing does not qualify its patch level, signing keys or production
Android security. It is not bundled or published as a production guest.

The same source passed 84 component tests per ARM64/x86-64 job (one Windows-only
skip), including current native GUI installer tests, and a fresh byte-identical
Debian ARM64 rootfs repeat/native desktop boot. Core JR kernel protections and
installer/UFS source files match baseline hashes; existing actual-kernel and
multi-gigabyte installer qualification are inherited, not claimed rerun.

Detailed reports, attempts, source hashes, screenshots and provenance are in
`hardware/build017-evidence/verification.json`, `android-verification.json`,
`kernel-compatibility.json`, `image-inventory.json` and `attempts.json`.
The reports ZIP SHA-256 is
`32f5438039617975ad91a764ad33d610ca4a6aea00388a2b5d7415173f70f795`.
The repository has zero registered self-hosted runners; the available ARM64
host has no KVM device. ARM64/crosvm Android boot, actual JR-kernel Android
execution, compositor/Mali integration and physical qualification therefore
remain blocked. The x86-64 result does not close those gates.

## Reproduce in an authorized virtual development environment

Run `.github/workflows/android.yml` on standard public hosted runners, with
preexisting authorized SDK licenses, the official API35 default image and the
pinned `android/Dockerfile`. The workflow supplies only temporary writable
AVD/output directories and read-only SDK/source. `android/run-test.sh` checks
loader/KVM requirements and runs `android/test-runtime.py`. It does not change
host device modes/groups, start Android on login, download anything on JR
startup or expose physical disks. Tests fail closed on missing tools, image
tag, real boot/app confirmation, security/kernel probes, resource cap or
leftover runtime processes. SDK packages are inventoried by exact bytes;
sdkmanager's moving package revision is not claimed an immutable build pin.
Do not copy SDK/AVD images or private ADB keys into release artifacts.
