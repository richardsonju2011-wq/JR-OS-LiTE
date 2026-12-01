# Build 004 first-boot runbook

Build 004 starts at `784ca8f50695551feb7037ca072f7c7759dd0b35`. Its first milestone is an external Skywalker boot with the upstream session and JR package. Android guest integration is outside this milestone.

## Builder and pinned inputs

- Use an authorized x86-64 Linux host with SDK chroot, namespace, and loop-mount access. Ubuntu 22.04 is the upstream-supported host. The project full-image preflight requires 32 GB RAM and 200 GB free on the checkout filesystem. The Windows ThinkPad had 31,750,320,128 bytes free on C: at inspection and provides no usable Linux SDK host.
- Use public ChromiumOS snapshot 89130 at manifest `87429e3b36a337391ad4bd02c58535f3393bf1d3`. It pins Chromite `0ebfdd6bf627b1b3b3f3c9a60a4163e4f3785c9e`, board overlays `5e9aa5037f8a3cdacc8592caeb8ca6d268a93d99`, and chromiumos-overlay `6829049d31e3fafbbe230784b4dbf4148c1fb880`. Use that checkout's SDK version configuration instead of a separately chosen SDK.
- The target is `skywalker`, ARM64 MT8189, with the board and baseboard profiles plus the MediaTek kernel and FIT configuration. The target depends on Skywalker/baseboard BSP and model config, the ARM64 cross-toolchain and kernel, firmware and graphics runtime, the Chromium package and dependencies, and the JR package. JR directly requests `dev-lang/python:3.11[tk]`, `chromeos-base/sommelier`, and `x11-base/xwayland`. The public overlay at the pin contains `xwayland-1.20.14-r14`. Dependency resolution for Tk/Tcl, Sommelier, Xwayland, and the remainder of the image is pending the matching sysroot. These atoms are required inputs, not diagnosed Portage errors.
- An anonymous listing of `chromeos-prebuilt` returned HTTP 401 for both `board/skywalker/` and the ARM64-generic comparison. The public image archive returned an empty Skywalker prefix and a populated amd64-generic comparison. Neither check establishes the existence of an authorized complete Skywalker package cache. Resolve the actual inherited binhosts inside the SDK and record what the resolver reports. Reuse only a matching board, package version, ABI and USE flag set.
- No configured no-cost machine met the full requirements. Standard public GitHub runners are useful for independent package builds but provide 14 GB disk. An existing authorized lab, community, or personal machine with the required storage and privileges remains the no-purchase full-build option.

[Pinned public manifest](https://chromium.googlesource.com/chromiumos/manifest/+/87429e3b36a337391ad4bd02c58535f3393bf1d3/snapshot.xml) · [ChromiumOS host requirements](https://www.chromium.org/chromium-os/developer-library/getting-started/hardware-requirements/) · [Prebuilt infrastructure review](build-infrastructure.md)

Native x86-64 and ARM64 GitHub runners built `jr-os-lite-0.0.3` using Portage in pinned Gentoo containers. The jobs verified the Upstart file, executable launcher and Python payload in Portage's image directory. These are package-phase checks in Gentoo. Skywalker dependency resolution and ChromeOS session startup still need a ChromiumOS SDK. [Build 004 CI](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46636422170)

## Commands on the Linux builder

Create a dedicated empty directory for ChromiumOS and initialize it with the public manifest. Use `repo` from the ChromiumOS-supported host toolchain.

```sh
repo init -u https://chromium.googlesource.com/chromiumos/manifest \
  -b 87429e3b36a337391ad4bd02c58535f3393bf1d3 \
  --manifest-upstream-branch=refs/heads/stable -m snapshot.xml -g default
repo sync -j2
```

From the ChromiumOS checkout, record the SDK pin and establish the chroot and target sysroot. The SDK's host setup may fetch and install build dependencies into its own environment.

```sh
cat src/third_party/chromiumos-overlay/chromeos/binhost/host/sdk_version.conf
./chromite/bin/cros_sdk -- true
./chromite/bin/setup_board --board=skywalker
./chromite/bin/cros_sdk -- portageq-skywalker envvar PORTAGE_BINHOST
```

From the JR repository, point the wrapper at the synchronized checkout. The binary-only check is diagnostic. An incomplete cache calls for normal dependency resolution and source fallback.

```sh
python3 -B scripts/build.py --checkout /path/to/chromiumos --stage prebuilts --execute
python3 -B scripts/build.py --checkout /path/to/chromiumos --stage dependencies --integrate-jr --execute
python3 -B scripts/build.py --checkout /path/to/chromiumos --stage jr-package --execute
python3 -B scripts/build.py --checkout /path/to/chromiumos --integrate-jr --execute
```

The preflight stages use Chromite's `--pretend`. Chromite may still initialize or update the SDK/sysroot. The JR package stage requests only the JR atom and its dependencies. Keep the matching sysroot and cache for the image stage. If the integrated dependency check fails, also run `--stage dependencies` without `--integrate-jr` to isolate upstream board failures. If needed, use the base-only image as a firmware and startup diagnostic and label it upstream ChromiumOS. [Pinned Chromite command](https://chromium.googlesource.com/chromiumos/chromite/+/0ebfdd6bf627b1b3b3f3c9a60a4163e4f3785c9e/cli/cros/cros_build_packages.py) · [Pinned board setup](https://chromium.googlesource.com/chromiumos/chromite/+/0ebfdd6bf627b1b3b3f3c9a60a4163e4f3785c9e/scripts/setup_board.py)

## Image and USB acceptance

On successful compose, verify `SHA256SUMS` from the generated evidence directory with `sha256sum -c SHA256SUMS`. The wrapper also records the resolved manifest, package and image logs, overlay hashes, and GPT report. Inspect the package inventory and rootfs for the JR job and payload. Verify the kernel signature against the device's permitted signing trust, rootfs verification, and the ARM64 FIT configuration for the unit's exact SKU and firmware configuration.

The handoff reports USB boot enabled. Existing official-only signing or a developer key restriction can still reject a locally signed kernel. Review the device's current policy without changing it. The ChromiumOS startup source uses root-device discovery for stateful handling. Audit that path and all other boot-time writers, then establish internal-storage isolation before the first physical USB test. If isolation or signing is unresolved, stop before booting on the Chromebook. A separate approval is required to write USB media. Record observed boot, login, JR session startup, restart/logout and shutdown before describing the image as bootable. [Firmware policy](https://www.chromium.org/chromium-os/fwmp/) · [Startup source at the project pin](https://chromium.googlesource.com/chromiumos/platform2/+/6e3f3babb68dfe744936bed4f16a96099f6b8e81/init/startup/chromeos_startup.cc)
