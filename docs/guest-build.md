# Prepare an ARM64 Android guest

Use an ARM64 AOSP guest prepared for direct crosvm boot. The runtime consumes an uncompressed ARM64 Linux Image, a prepared initrd, raw disks in guest enumeration order, and the guest-specific kernel command line. The initrd must supply any bootconfig required by the guest, and the guest must support the configured VirtIO transport and a volatile writable data path. The host controller keeps its disk files read-only. [Linux ARM64 boot protocol](https://docs.kernel.org/arch/arm64/booting.html) · [crosvm requirements](https://crosvm.dev/book/running_crosvm/requirements.html)

AOSP publishes `aosp_cf_arm64_only_phone-userdebug` as an ARM64 Cuttlefish target. Start with the same build ID for the device images and host tooling. Its assembler rewrites boot parts as needed, builds a composite disk, and prepares a writable overlay. Use that documented stack on a compatible Linux ARM64 KVM host for the reference test. Its composite disk and Android sparse images are different from the raw files accepted by JR's isolated controller. No Cuttlefish payload has been qualified for the JR controller. [AOSP Cuttlefish setup](https://source.android.com/docs/devices/cuttlefish/get-started) · [Cuttlefish assembly](https://android.googlesource.com/device/google/cuttlefish/+/refs/heads/main/host/commands/assemble_cvd/README.md)

Once an ARM64 guest is prepared and its files hashed, supply a JSON manifest with an `aosp_build` ID or revision, `kernel` and `initrd` objects, an ordered `disks` array, and `kernel_params` from that guest. Each artifact object has a `path` relative to the manifest or absolute, and its own `sha256` value. Keep the manifest alongside the reviewed upstream instructions for that guest. The command validates the disk container and kernel architecture and only emits a profile after every digest matches.

```sh
python3 -B scripts/guest_profile.py --manifest guest-artifacts.json > android.json
python3 -B scripts/desktop.py --android-profile android.json
```

The generated profile selects one vCPU and 1 GiB of RAM for the first isolation test. Choose the memory required by the specific guest within the runtime limits. The image integration job checks for a deliberately packaged profile at `/etc/jr-os-lite/android.json`; the default package includes no guest profile or image. Verify actual boot, Android userspace readiness, input, display, resource reclamation, and storage isolation before publishing Android support.
