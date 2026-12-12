# Build 020 media, installation and recovery

**No qualified installer download is available yet.** These are the required
final procedures and checks, not instructions to flash a research candidate.
See [current acceptance gates](build020-acceptance-current.md).

## Current reproducible engineering checks (not released downloads)

The base x86 live profile at `ad60454` passed actual ISO byte-for-byte repeat
and BIOS/UEFI optical/virtual-USB boot tests in
[48984973476](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/48984973476).
Its withheld SHA-256 is
`2e6d642de680ce8853ecf288dcaf4c764885a9d84fbe645a7e768e604f46cf11`.
It excludes Calamares. These boots reach native initial setup with
`graphical.target` active; they do not qualify a completed desktop login,
installation, Secure Boot or a physical computer.

Use the existing manual **Qualify actual x86 live ISO and virtual USB boot**
workflow on `build-020-qualification-fix` to reproduce construction on an
authorized Linux runner. `disk_installer=false` reproduces the base profile;
`true` stages the still-gated genuine Calamares profile. The workflow is the
executable command record: pinned Debian container, signed dated APT inputs,
rootfs construction, lightweight real GRUB mastering repeat, actual complete
ISO repeat, then four boot tests. Reports/screenshots are uploaded; images are
withheld. `release/master-live-iso.sh` controls only its construction process's
wall clock, leaving monotonic time and the host clock unchanged. Its build-only
`faketime` library is not copied into the runtime rootfs.

Native installer authentication/accessibility/cancellation passed separately
in [48984379059](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/48984379059).
The required standard Debian `dbus-x11` dependency is now staged in the live
profile. The Calamares-enabled ISO also passed strict repeat and all four virtual
firmware/media boots at 0c9145f/49011406402, including normal machine-ID generation.
Its withheld SHA-256 is
`fc7357ec8b6d86667a1ad3937792f4eac060849f30c8db9b41320c59d4ba2005`.
Only the generated ldconfig auxiliary cache is omitted; `/etc/ld.so.cache` and
AppStream metadata remain. The graphical frontend and opt-in disposable-target
preflight have separate pending tests. Capacity/partition-page cancellation cannot substitute
for actual disk installation and a firmware boot of the installed result.

The clean ARM research composition in
[48981363949](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/48981363949)
uses the explicitly frozen `6217e5b` rootfs and newly generated module-signing
certificate, not a blanket qualification of the latest source tree. Real
same-build security/Lite tests, unchanged keyboard/audio/UFS-isolated device
tree, FIT-contained kernel identity and GPT inspection passed. A subsequent
host-side BIN copy failed permissions; the correction keeps the copy inside
the construction container. GNOME startup/visible desktop and corrected packaging passed together in
[48985559929](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/48985559929). Never relax the old exact-input guard or reuse a private
signing key to imitate an earlier kernel hash. Final source integration,
latest-image runtime coverage and all physical/firmware gates remain required.

## Files and checksums

Final release names are `JR-OS-LiTE-x86_64.iso` and
`JR-OS-LiTE-Obiwan-ARM64.img`. A release must include `SHA256SUMS`, exact source
commit, package/source inventory, licenses, build commands and qualification
reports. Current CI keeps candidate binaries private to its disposable runner;
it uploads reports only. A hash proves byte identity, not bootability or safety.

Read-only checksum commands after obtaining a qualified release:

```powershell
Get-FileHash -Algorithm SHA256 .\JR-OS-LiTE-x86_64.iso
Get-FileHash -Algorithm SHA256 .\JR-OS-LiTE-Obiwan-ARM64.img
```

```sh
sha256sum -c SHA256SUMS
```

Compare against the published release manifest, not a hash from an unrelated
build or test fixture. No checksum is fabricated for an absent release image.

## Standard Intel/AMD PC

1. Confirm the exact PC architecture is x86-64. Review the release's BIOS/UEFI,
   Secure Boot and peripheral compatibility report. Do not change security
   settings to make an unqualified image boot.
2. Use an approved disposable USB drive with enough capacity. Independently
   identify its model/capacity; all its contents will be replaced. Use a raw
   image writer's disk-image mode, not file-copy mode. Reconfirm the selected
   external target before authorizing the write. This development pass does not
   write any physical USB drive.
3. Verify full written-image readback against the ISO SHA-256. Boot through the
   machine's existing one-time external boot menu. The BIOS and UEFI virtual
   CD/USB results must correspond to the exact released image bytes.
4. The finished image must show graphical **Try JR OS Lite** and **Install JR OS
   Lite** options. Initial live-media work exposes Try while the disk installer
   remains unqualified. Do not treat the current image-file copier as a disk
   installer.
5. In Try mode, unrelated internal filesystems must remain unmounted, local
   swap and persistence disabled. Confirm live isolation before installation.
6. Install must require native authorization, explicit target review and a
   separate destructive confirmation. Boot media, mounted disks and unsafe
   targets must be rejected. This path requires disposable-virtual-disk tests
   before release, including cancellation/failure, firmware boot of the result,
   shutdown/reboot and filesystem integrity.

The current ISO assembler uses Debian precompiled kernel/live-boot and GRUB.
Its first qualification does **not** establish a Secure Boot signing chain,
authenticated disk installation, arbitrary PC hardware support or Stable status.

## Obiwan Rev 3 Chromebook

Only the exact Skywalker/Obiwan Rev 3, MT8189, SKU `0x20003`, FW_CONFIG
`0x42400000` candidate is relevant. An ARM64 ISO or another board's image is not
interchangeable. Current research signatures use public developer keys and do
not establish acceptance by the device's existing firmware policy.

Chromium's documented [Recovery Utility local-image flow](https://www.chromium.org/chromium-os/developer-library/getting-started/setup-chromebook/)
selects a `.bin` file. Qualification must separately demonstrate the actual
supported utility can select/write/read back this release. If a byte-identical
`.bin` compatibility copy is supplied, its digest must exactly match the `.img`.
Changing a filename cannot fix FIT signatures, firmware policy or hardware.
The extension's actual `.img` selection behavior is currently unverified.

Do not enter ChromeOS recovery installation to boot JR OS. Recovery installation
and external boot are different operations. Do not follow the linked document's
firmware-setting or internal-install commands: those actions are outside this
project's authorization. No `crossystem`/`flashrom` probing is permitted.

Once all gates and an explicit physical-USB write approval exist, the final
hardware procedure is: verify image/hash; identify an approved disposable USB;
use the qualified local-image writer flow; verify full readback; attempt only
an external boot permitted by the **existing** firmware policy. Stop on policy
rejection. Do not disable protections or install another bootloader.

The live environment must not expose or mount the internal UFS controller
`112b0000.ufshci`. Offline disabling in the exact final DT must be followed by
physical read-only ancestry/isolation diagnostics. Never identify internal
storage solely by a `/dev/sdX` name. The physical installer must reject internal
UFS even after confirmation; an authorized separate external target is needed.

## Recovery without changing internal storage

Power off, remove JR media and boot the existing internal ChromeOS through its
normal path. Do not select an option that resets the machine, changes secure
mode or installs recovery content. Preserve the original firmware and internal
partitions throughout testing.

Google's [ChromeOS recovery guide](https://support.google.com/chromebook/answer/1080595)
describes a separate recovery operation that can erase local data. That is not
authorized or needed for these non-destructive external-boot tests. If internal
ChromeOS no longer starts, stop testing and obtain owner direction before any
recovery write.

## Reproducing development candidates (disposable Linux only)

`.github/workflows/live-media020.yml` builds a real hybrid ISO and boots it
through BIOS/UEFI from optical and virtual USB media with a writable sentinel
disk. It uploads structure, hash, boot and isolation reports, not the ISO.
`release/build-live-amd64.sh` requires the existing native amd64 rootfs artifact;
it installs dependencies only inside its disposable container.

The existing kernel workflow's `current_payload_only=true`,
`skip_current_installer=false`, `compose_clean_candidate=true` path rebuilds the
unchanged ARM candidate, replays actual security/large-copy tests and composes a
separate clean current-rootfs board candidate. It rejects CI account/password/
timer/autologin contamination. `installer-source.img` is a **test fixture** and
must never be offered as the physical installer.

These builds use regular files and virtual devices only. No host dependency
installation, physical disk write, firmware or Chromebook-setting change is
performed. All applicable gates remain required before publication.

## Composition-only reproduction of the qualified ARM baseline

The manual `compose-obiwan020.yml` workflow deliberately checks out qualified
source `6217e5b1ca26b7e1fc2e9e0d1a88803c6227dac4`, rebuilds with the existing
compiler cache, and verifies the six exact inputs in
`release/qualified-obiwan-inputs.json` before reusing any earlier virtual tests.
It applies only the new composition wrapper, then checks the unchanged isolated
DT and FIT hashes and actual IMG/BIN byte identity. A changed input fails closed.
The output remains a research candidate with binaries withheld; offline packaging
is not a Recovery Utility writer test, firmware acceptance or physical boot.

Native installer branding follows the [Calamares 3.3.14 descriptor schema](https://github.com/calamares/calamares/blob/v3.3.14/src/branding/default/branding.desc). The actual first GUI trial caught its required slideshow field; the corrected profile uses one original static JR SVG and no log-upload server. Native GUI/cancellation and complete disk installation remain separate gates.

The mastering fix uses [documented xorrisofs reproducibility controls](https://manpages.debian.org/bookworm/xorriso/xorrisofs.1.en.html), with a payload-derived non-secret disk UUID and the fixed build epoch. Recovery Utility and firmware gates are unaffected. The installer accessibility experiment uses the already packaged [upstream X11 bus advertisement hook](https://github.com/GNOME/at-spi2-core/blob/main/bus/00-at-spi), not relaxed pkexec environment or X access permissions. Both changes require actual qualification.
