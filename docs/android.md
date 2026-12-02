# On-demand Android

Build 017 adds a tested opt-in **x86-64 development** Android Emulator backend
with actual AOSP boot/Settings/kernel-probe and stopped resource results.
See [Build 018](build018-android.md) and [Build 017](build017-android.md). ARM64/crosvm/MT8189 remains unqualified;
the commands below describe the preserved prepared-guest path.
Android remains off at startup.

JR adds no Android autostart or idle daemon. A Linux test host needs an accessible KVM device and a crosvm binary built for the guest's architecture and desired features. Keep the crosvm sandbox and host security settings in effect. The supervisor defaults to one virtual CPU and 1024 MiB of guest RAM, limits the guest to one or two CPUs and 512–2048 MiB, and checks available host RAM before starting. [crosvm requirements](https://crosvm.dev/book/running_crosvm/requirements.html) · [Debian crosvm package and feature list](https://packages.debian.org/sid/crosvm)

## Run an explicitly prepared guest

Use only Linux test assets you can verify and are allowed to use. The supervisor takes a local Linux guest kernel, an optional initrd, and read-only raw virtual disks. The Android guest needs a matching device layout and its own volatile writable storage if it requires writes. This profile grants it no host USB passthrough or guest network device. On a compatible crosvm build, the optional user-owned Wayland socket selects the 2D display path. GPU acceleration remains to be verified.

```sh
python3 -B scripts/android_runtime.py start --kernel /assets/guest-kernel \
  --initrd /assets/guest-initrd --disk /assets/guest-system.raw
python3 -B scripts/android_runtime.py status
python3 -B scripts/android_runtime.py stop
```

Start keeps the supervisor in the foreground. Use another terminal to query or stop it. If `XDG_RUNTIME_DIR` is unavailable, put `--runtime-dir PATH` before each subcommand and choose the same short, private owner-only directory for each invocation. A `running` status means the monitor's control socket exists. It does not signal guest readiness. Stop requests monitor termination, and does not negotiate an Android shutdown.

Use `python3 -B scripts/desktop.py --android-profile /assets/profile.json` for the same controls in the JR desktop. Optional `--runtime-dir PATH` works here too. Asset paths in the JSON are relative to the profile file unless absolute.

```json
{
  "kernel": "guest-kernel",
  "initrd": "guest-initrd",
  "disks": ["guest-system.raw"],
  "cpus": 1,
  "memory_mib": 1024
}
```

Optional fields are `kernel_params` and `wayland_socket`. App shortcuts are an independent development mode for a guest that already has an authorized ADB transport on the same host. Set `adb_serial` to the explicitly authorized guest serial in the form `127.0.0.1:PORT` and supply an `apps` list of `{"label": "Settings", "component": "com.android.settings/.Settings"}` entries. The launcher uses an existing ADB server on `127.0.0.1:5037` after checking that a monitor is active. It does not start the server or create any guest transport. Use the Android launcher in the guest display when running the isolated profile. [Android Activity Manager](https://developer.android.com/tools/adb#am) · [ADB host and shell services](https://android.googlesource.com/platform/packages/modules/adb/+/refs/heads/main/docs/dev/services.md)

## Guest candidates and acceptance

Google publishes ARM64 Cuttlefish test images and same-build host tooling. Cuttlefish assembles a composite virtual disk with an overlay and may rewrite boot components as part of its own launch flow. Treat those prebuilds as a candidate for evaluation with that host tooling, not as raw input already compatible with this supervisor. AOSP Trout is another VirtIO reference, with an Automotive userspace. No AOSP guest image is bundled. [Cuttlefish prebuilt images](https://source.android.com/docs/devices/cuttlefish/get-started) · [Cuttlefish disk assembly](https://android.googlesource.com/device/google/cuttlefish/+/refs/heads/main/host/commands/assemble_cvd/README.md) · [Trout reference](https://source.android.com/docs/automotive/virtualization/reference_platform)

The tests exercise command arguments, socket lifecycle, and app intents against simulated endpoints. Before claiming real Android support, verify a booting ARM64 guest, display and input, the separately authorized app-launch path, measured resources before and after stop, and storage isolation on the target. Keep all guest files off Chromebook internal storage during development.
