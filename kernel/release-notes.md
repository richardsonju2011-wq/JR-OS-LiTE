Build 014 compiles an ARM64 kernel from pinned ChromiumOS 6.6.141 source using
the documented MediaTek configuration fragments and explicit JR changes. This
prerelease contains verification reports and resolved configurations only.
No kernel, module, private key, FIT payload or boot disk image is distributed.

The workflow requires compilation, same-kernel QEMU enforcement and native desktop
tests, merged keyboard/audio/UFS DT checks, offline vboot signature verification,
GPT composition and same-kernel virtual GPT startup. Reference configuration is
a supported public reconstruction, not an exact stock config. No actual MT8189
or Depthcharge/FIT execution is claimed by QEMU results.

Module keys are ephemeral CI development keys. Production signing, verified-root
integrity, reviewed userspace confinement policies, exact stock equivalence,
firmware acceptance, early isolation and physical hardware validation remain
qualification requirements. Android remains off at startup; no Chromebook
firmware, security setting or internal storage was modified. Budget: $0.

Build 014 stages a matching source-rebuilt systemd library to preserve no-symlink target lookup and pinned-target mount race protection without disabling the kernel LSM. The same-kernel VM must pass mount regression checks before security and graphical completion markers are accepted. The original rootfs archive remains preserved.
