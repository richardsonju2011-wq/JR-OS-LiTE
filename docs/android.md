# Android runtime investigation

Build 001 adds no Android guest assets, host services or startup hooks. Audit the built upstream package list before relying on this policy for an image. Stock ChromeOS ARCVM runs Android inside crosvm. Public crosvm source provides a virtual machine monitor, while the ARCVM guest image and integration need their own availability and licensing review. Plan without proprietary ARCVM components, Google Play or OEM recovery assets. [ChromiumOS VM architecture](https://www.chromium.org/chromium-os/developer-library/guides/containers/containers-and-vms/), [crosvm source](https://chromium.googlesource.com/chromiumos/platform/crosvm/)

Start feasibility work with an AOSP ARM64 guest in crosvm. Verify that the selected host kernel and firmware expose usable ARM64 KVM, build a redistributable guest with an appropriate virtio configuration, then test display, input, networking and audio. Guest acceleration depends on the host graphics stack and virtio GPU integration. [AOSP build documentation](https://source.android.com/docs/setup/build/building), [crosvm documentation](https://crosvm.dev/book/)

Waydroid is a secondary feasibility candidate. It shares the host kernel and expects Android binder plus memfd or ashmem support. Verify those facilities, container integration, Wayland display and graphics on the selected ChromiumOS build without loosening host security policy. [Waydroid kernel requirements](https://docs.waydro.id/debugging/getting-essential-information)

The runtime acceptance test should show no guest or JR runtime daemon before launch, successful manual start and stop, and release of guest CPU and memory after stop. Guest storage must stay off internal Chromebook storage in this project's hardware tests.
