# Build 019 native desktop qualification

Baseline: f71be70. Build 019 implements a native full-screen dark/turquoise Tk/X11 desktop with Openbox window management. It uses software rendering. Android remains disabled at startup; no physical boot binary or Stable designation is issued.

## Implemented

- Full-screen desktop with persistent color and PNG wallpaper controls.
- Searchable installed application launcher, actual application execution, taskbar window switching and reserved window-manager work area.
- File manager and terminal integration; clock and read-only battery, link and ALSA Master volume indicators. Missing observations display n/a.
- Real session D-Bus notification delivery and bounded text history. Interactive notification actions, images and persistence across login are not advertised.
- Quick controls for ARandR, pavucontrol and nm-connection-editor, backed by packaged Debian display, PulseAudio and NetworkManager components. Actual Chromebook device configuration remains unqualified.
- RAM/load/process information through the existing System panel.
- Existing on-demand Android controls integrated as shell windows, with accurate ARM64/Mali limitations.
- New Try/Install entry and dark installer styling. The regular-file streaming, integrity, progress, cancellation and failure-handling engine is preserved; physical targets stay unavailable.
- JR Plymouth theme installed into the rootfs and exercised in a generic Debian ARM64 QEMU initramfs. Serial diagnostics and framebuffer console remain available. Target-kernel/FIT splash support is not established by this VM result.
- Automatic Build 019 installed-component fingerprint, including the new shell source.

## Verified results

Native UI source 19c47d9 passed ARM64 and x86-64 at 1366x768 and 1920x1080 in run 46961851908. Tests actually search and launch a desktop entry, persist color/wallpaper settings, deliver a D-Bus notification from another process, open file-manager/terminal windows and open the real installer. Captures are native Xvfb framebuffers, not browser previews or mockups.

| Architecture | Resolution | JR process RSS | JR plus Openbox RSS | JR CPU, one core = 100% |
| --- | --- | ---: | ---: | ---: |
| ARM64 | 1366x768 | 44,940 KiB | 63,788 KiB | 0.61% |
| ARM64 | 1920x1080 | 44,956 KiB | 63,788 KiB | 0.61% |
| x86-64 | 1366x768 | 46,020 KiB | 66,144 KiB | 0.75% |
| x86-64 | 1920x1080 | 45,956 KiB | 65,964 KiB | 0.60% |

These are short sampled windows (~6.6 seconds), not absolute peaks or extended stability results. Shell plus Openbox meets the 100 MiB target in these tests. Separate applications, Xorg, system services and Android are excluded; this is not a whole-system memory claim.

Real AOSP x86-64 baseline and compact profiles passed two boot/Settings/Binder/memfd/SELinux-Enforcing/stop cycles each through the new shell at 19c47d9, run 46961852000. All stopped runtime samples have zero processes, RSS and CPU. Android memory remains above the Build 018 1-2 GiB target. ARM64 Android and Mali remain unqualified.

Final packaged source 1df340b passed component tests and a byte-identical ARM64 rootfs repeat/native graphical boot (run 46962477100, job 143754092910). SHA-256:

    928799d6ab4335c45687d5799ff3223190e9dea4607b6699711ffb98bff8dfe1

Actual QEMU frame boot-017 shows JR Plymouth, boot-027 shows diagnostic console output, and boot-051 shows the full-screen desktop. The VM uses the generic Debian ARM64 virtual-test kernel, not the target JR MT8189 kernel. Images are not resized, composited or synthesized.

Kernel/security/UFS and Android runtime source guards match Build 018. Non-GUI installer function ASTs match baseline; fresh component GUI-copy tests pass on both architectures. The large Build 015 installer and custom-kernel security evidence is inherited, not unnecessarily rerun. The new shell/WM/notification sources are development software and have not received production-security qualification.

## Reproduction and limitations

Run .github/workflows/desktop019.yml for pinned Debian containers and both-resolution native captures; android.yml for real Android through the shell; debian.yml for pinned rootfs repetition, ARM64 boot and actual QMP framebuffer captures. No physical disks are exposed. Boot capture uses a loopback-only virtual display inside the disposable container. Development login fixtures remain outside the rootfs archive.

Hardware-backed Wi-Fi/audio/display/battery controls, MT8189 rendering/power, ARM64 Android, firmware acceptance and early physical UFS isolation remain unqualified. The public release contains source, PNGs, measurements and checksums only. No Chromebook firmware, security setting or storage is accessed or changed. Budget spent: .

Historical captures at evidence/arm and evidence/x86 originate from c56a573; evidence/final originates from eafdbcb. Current qualified captures are under evidence/qualified. Early failed runs involved a telemetry/autostart test assertion, a missing disposable D-Bus UID identity, and an outdated boot smoke-test window title. Earlier black boot frames were not claimed as a splash. The final real boot captures supersede those attempts.
