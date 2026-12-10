# Build 020 userspace compatibility rootfs builder

Latest verified checkpoint: source `8e3f303` passed both Linux component suites, all four actual authenticated desktop-switch/lock jobs, both native first-account/reboot jobs, both native App Center install/launch/remove jobs, and all four optional automatic-login/reboot/negative-positive lock jobs. Original logs, unchanged PNGs and SHA-256 provenance are preserved under `hardware/build020-evidence/8e3f303-*`. Manual metadata refresh is not a completed package upgrade; browser-install choices remain separately unqualified.

The same updated payload passed actual ARM64 candidate-kernel desktop/security boots and a real 2,485,125,120-byte GUI cancellation/retry/copy, matching pre-installed-boot SHA-256 `5096ba0493d5dc6d3d4bd35c80ade58e3786e0daf9332de5fd0c4eb52a4b1590`, installed native desktop, five desktop restarts per disk, actual reboots/security replay and read-only fsck (job 145476424324/run 47458059009). Installer maximum RSS: 45,112 KiB; 61 stability samples over 754.966 seconds. This includes the final setup authorization deadline and per-agent renderer optimization. Direct-kernel QEMU does not exercise target FIT/firmware acceptance or prove physical UFS isolation.

Strict repeated ARM64 rootfs build and native Lite boot/shutdown passed (145475851215/run 47457888676); archive SHA-256 `efedfdf5f5e612c4f0291fc39d1045c223cfc326fa515321b9c67d14adf8ead8`. Both 49,296-entry manifests are byte-identical; report publication now succeeds. Same-runner immutable-archive agent comparisons passed both architectures at run 47457888658, with matching selected kernel and emulator/package stack. Full Lite desktop RSS initially: x86 91,216 KiB / ARM 88,440 KiB; after native authorization: x86 110,152 / ARM 107,688 KiB. The after-use below-100-MiB target remains unmet. Earlier cross-run archive variance remains unexplained, not erased by current matching repeats.

RC1 remains incomplete: after-use memory, visible early candidate splash, optional browser installation/update-path and production-security qualification remain open. Physical firmware/UFS/peripheral gates remain independent. Android stays off; kernel source/config, overlays, Android runtime and physical Chromebook unchanged; physical binaries withheld; no Build 021; expenditure $0. A test-only pending correction supplies an explicit 50-second ScreenSaver client deadline inside the existing 60-second process bound; native password/lock assertions and policies are unchanged and its next runtime result is not inferred from these passes.

Use an existing Docker installation on a native ARM64 or x86-64 Linux development machine. These commands are for development/CI, not the Chromebook. They install no host dependencies and do not write installation targets.

The prepared builder uses a separate disposable compiler stage. It obtains Debian at-spi2-core 2.56.2-1+deb13u2 through signed snapshot indexes, checks the exact source descriptor, and changes only its session-registration timeout from one to thirty seconds. The actual stock/patched daemon protocol regression must pass. The rebuilt daemon must reproduce the independently qualified architecture-specific SHA-256. Compiler tools and source build trees never enter the final rootfs builder stage.

For native ARM64:

```sh
BASE=debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
BUILDER=$(bash debian/prepare-rootfs-builder.sh "$BASE")
mkdir out-build020
docker run --rm -v "$PWD:/input:ro" -v "$PWD/out-build020:/out" \
  -e JR_BUILD_ARCH=arm64 -e JR_DEBIAN_SNAPSHOT=20261130T000000Z \
  "$BUILDER" bash /input/debian/build-rootfs.sh
(cd out-build020 && sha256sum -c SHA256SUMS)
```

For native x86-64, use `JR_BUILD_ARCH=amd64` and base `debian@sha256:ab3b3c8c5159eebfca4376430132d53c4d425f869c765ecbe47177a030da575d`.

Rootfs assembly validates the daemon/patch hashes, ELF architecture and exact installed Debian version. A recorded local diversion preserves Debian's original daemon. The installed override manifest and patch are under `/usr/share/jr-os-lite/compatibility`; this is explicitly a JR-modified userspace component. Upstream copyright remains installed. The temporary compiler-component staging directory is excluded from the archive.

APT holds/pins protect the systemd and accessibility compatibility families. App Center also verifies the installed daemon hash. Ordinary APT remains available, with critical updates requiring compatibility review. These RC1 restrictions are not production security/update qualification.

The isolated experiment's four actual ARM64/x86-64 GNOME/Lite switching and authenticated-lock trials passed at `696eb5e`. The prepared-builder integration requires its own fresh rootfs, account, store, switching and candidate-kernel/installer results; those passes must not be inferred from the experiment. No physical boot binary is produced or released by these commands. Android remains off.

The candidate now configures only the native 2D first-account wizard to Cairo, retaining its original desktop launcher through a diversion. GNOME/Mutter and ordinary application renderer defaults remain unchanged. Both native account/setup/reboot/password/persistence jobs passed at 977ee7a (run 47442956808). This does not qualify target GPU support or every optional setup variant. GTK documents the supported renderer at https://docs.gtk.org/gtk4/running.html .

## Locked service-account date reproducibility

The Dec 10 read-only archive audit identifies exactly seven package-created service dates as the cross-day difference from the qualified Dec 5 payload. `normalize-build-account-dates.py` preserves the qualified day 20792 for only those locked system accounts in both shadow files. It does not normalize root/base accounts or human passwords and is excluded with `/input` from the runtime image. The archive checksum remains the acceptance gate; no restored archive identity or GNOME lock success is claimed before CI. See the redacted original report under `hardware/build020-evidence/a15c83b-48546114454`.
