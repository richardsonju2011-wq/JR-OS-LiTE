# Build 002 roadmap

1. Completed source recovery, original test replay, and publication of the original refs. Implemented a pinned build and image-inspection path.
2. Obtain access to an authorized x86-64 Linux builder meeting the resource and privilege checks. Sync the pinned public checkout and resolve Skywalker packages. Compile the upstream base image and retain the manifest, log, package inventory and hash. Inspect its kernel/FIT, rootfs verification, signing and redistribution terms.
3. Match the exact Obiwan Rev 3 SKU and firmware configuration. Establish external boot with the device's existing settings and verify internal storage stays untouched from early boot through shutdown. On-device checks cover display, GPU, Wi-Fi, Bluetooth, audio, keyboard, touchpad, battery, suspend and thermals.
4. Integrate and test JR branding, desktop, Try and Install flows, settings and performance monitoring. Exercise the installer against disposable virtual disks, then seek approval for testing on authorized external media.
5. Prototype the on-demand AOSP guest. Test KVM, graphics, launcher behavior and lifecycle. Measure software idle behavior before and after integration. Package the tested image, source, build and installation instructions, checksums and hardware results.
