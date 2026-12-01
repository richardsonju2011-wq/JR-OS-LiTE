# Build 009 validation and remaining requirements

> Historical review: the device was reset before Build 011 round 1. Prior firmware flags/photos are not current evidence. See docs/build011-round1-review.md; do not retry retired firmware-query utilities.

Build 009 continues 0709a771fa64c94e24b77f70a5cc958043b3c38c. No physical disk,
firmware or security-setting changes are part of these commands. Follow the
Build 007 hardware runbook and Build 008 target provenance report.

## Rebuild ordinary candidate files

Use an existing Linux Docker builder (the free public ARM64 workflow is the
verified build path). Do not install host dependencies without approval.

```sh
mkdir out
BASE=docker.io/library/debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/debian/build-fit.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/debian/compose-candidate.sh
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/out" "$BASE" /bin/bash /input/debian/test-candidate-qemu.sh
python3 -B scripts/check_readiness.py hardware/build009-readiness.json
```

The last command returns 2 while reviews remain unresolved. These commands use
regular files; they do not write USB media. Do not trial or distribute the kernel
or disk candidate. The workflow publishes reports only. Pinned source files are
checked against SHA-256 before preprocessing. The package container currently
uses its configured Debian package repositories; tool versions can drift. Rootfs
inputs remain pinned to the original release hash/snapshot. Disk GUIDs vary, so
record every image checksum rather than claiming byte-identical GPT images.

The standard keyboard and RT5682S/RT1019P overlays are compiled with matching
bindings, applied to the vendor symbol-enabled base, then followed by controller
isolation. The final validator checks family, selected population, exact keyboard
map against the compiled overlay, codec/amplifier status, sound model and link
phandles, and disabled MMC/UFS/PCIe controllers. A negative test removes the
keymap and requires rejection. This is bounded structural validation, not full
binding-schema validation, electrical compatibility or firmware acceptance.

The GPT startup test uses the generic kernel with vendor modules in the disk,
so its kernel/modules do not match. It reached multi-user startup but logged
systemd-logind failures in the first observed run. Journal forwarding identified
the immediate cause: /var/lib remained read-only. The candidate staging step now
adds a root-only fstab entry to remount the already selected external root writable;
the preserved rootfs archive is unchanged. The test requires successful login
management startup and rejects read-only filesystem errors. It does not qualify
all service health. The pipeline preserves
candidate-qemu.log and candidate-qemu-result.json with observed failures, and
checks the original disk hash after snapshot-mode execution. The independent
rootfs graphical test adds matching generic modules to a temporary test tree;
its success does not resolve the candidate service failures.

## Security qualification

The inspected vendor config has a recorded rejection in
hardware/build009-kernel-qualification.json. Completing its offline assessment
does not qualify it for deployment. Required remaining evidence: stock config
and active security baseline, review of corresponding source and patches,
reviewed replacement configuration, reproducible kernel reconstruction/rebuild,
and runtime enforcement tests. Do not silently turn off required protections to
make the vendor kernel boot. A rebuild is not started with an invented baseline.

## Read-only stock evidence

In an existing authorized ChromeOS shell, run `sh scripts/collect_storage.sh`
from an already available source copy, or use the Python inventory if available.
No sudo, package installation, disk open, mount or setting write is used. The
collector records block major/minor, controller driver ancestors and DT compatible
bindings without hardware serials. UFS behind a SCSI disk named sda remains a
hypothesis until its actual parent driver is observed. The provided summary is
insufficient to identify that controller.

Stock inventory cannot prove candidate isolation. Offline final-DT checks cover
only declared controllers. Early firmware/initramfs review and eventual approved
external-session enumeration are still required. The current dev_boot_usb=0
blocks the developer external-boot path and must remain unchanged; no trial is
authorized by an offline signature check.

## Android investigation

The inspected vendor config enables CONFIG_KVM, CONFIG_ANDROID_BINDER_IPC and
CONFIG_ANDROID_BINDERFS, with binder,hwbinder,vndbinder device names. It disables
CONFIG_DRM_PANFROST and CONFIG_MALI. Compiled flags do not prove /dev/kvm access,
virtualization firmware support, functioning Binder or accelerated Mali rendering.

The preserved desktop is an Openbox/Xorg session. Waydroid requires a Wayland
session and Binder-capable host; it cannot simply be enabled in this desktop.
Current upstream instructions list Debian 13 backports availability, but that is
outside the preserved snapshot/rootfs and has not been installed or tested.
[Waydroid requirements](https://docs.waydro.id/usage/install-on-desktops)

crosvm requires working KVM; virtio-wayland needs a Wayland compositor, and other
virtual devices have additional host requirements. The existing JR controller
and prepared-guest validator remain the integration path, but no compatible AOSP
guest has booted here. Target KVM access and guest GPU/display integration remain
open. Keep Android off at boot; no container service, packages or autostart were
added. [crosvm requirements](https://crosvm.dev/book/running_crosvm/requirements.html)

## Release gate

Preserve the Debian ARM64 rootfs. Keep physical binaries withheld until kernel,
firmware, identity, isolation and hardware reviews pass. Record generic virtual
boot separately from vendor FIT execution and physical Chromebook boot.

## Verified publication

Source `0dd7a98fc4e1f65d9b7736edf42ac8f7e2086eda` passed the final tagged checks. [Reports-only release](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-009-review-3) contains 11 reports/checksum files and no boot binary. Downloaded evidence and source/run provenance are retained in hardware/build009-evidence. The final QEMU report has an empty service-failure list and an unchanged candidate hash; full service health remains unqualified. The root-only remount fix is verified in the generic VM. Physical MT8189 execution and security qualification remain blocked.
