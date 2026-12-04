# Build 020 userspace compatibility rootfs builder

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
