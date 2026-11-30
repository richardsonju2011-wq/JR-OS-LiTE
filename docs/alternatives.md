# Build without new hardware or cloud spending

## Prebuilt images

| Candidate | Verified availability | JR OS Lite use |
| --- | --- | --- |
| Google ChromeOS recovery | Google's index listed Lenovo Chromebook 100e Gen 5 (MTK), HWID pattern `^OBIWAN-NJHT.*`, stable version `16868.24.0`, SkywalkerMPKeys-v15. The listed ZIP responded with HTTP 200 and a content length of 3,032,360,665 bytes. The index gives no Rev 3 discriminator. | Keep it as OEM recovery media. Google documents that completing recovery erases internal storage. The project uses neither its files nor its signing keys. |
| Public ChromiumOS image archive | All 666 publicly listed top-level prefixes were searched. Skywalker and Obiwan had zero matches. Generic ARM64 and amd64 artifacts were listed. | Generic images could serve architecture-level testing. They provide no evidence of Skywalker firmware or drivers. |
| openFyde and ChromeOS Flex | openFyde's public repos contained no matching Skywalker, Obiwan, or MT8189 overlay. Flex's host requirements exclude ARM. | No compatible image established. |

These checks used catalog and object metadata. Image payloads were neither retrieved nor boot-tested. [Google recovery index](https://dl.google.com/dl/edgedl/chromeos/recovery/recovery.json) · [Google Chromebook recovery](https://support.google.com/chromebook/answer/1080595) · [ChromiumOS archive](https://www.chromium.org/chromium-os/developer-library/reference/tools/gsutil/) · [openFyde repositories](https://github.com/orgs/openFyde/repositories) · [ChromeOS Flex requirements](https://support.google.com/chromeosflex/answer/11542901)

## Keep JR components in user space

ChromiumOS verified boot protects the kernel and root filesystem. Editing them breaks the original verification chain. Access to a downloadable image supplies neither rights to republish proprietary contents nor the keys for its signing chain. Writable partitions can hold user data, but adding files there does not add a trusted boot hook or change the stock boot screen. The usable path now is a separate JR desktop and installer, which can run on a host that already provides Python/Tk. Chromebook user-space testing remains subject to the same internal-storage constraint. [Verified boot](https://www.chromium.org/chromium-os/chromiumos-design-docs/verified-boot/) · [Firmware Management Parameters](https://www.chromium.org/chromium-os/fwmp/)

To package the working tree's current committed revision as a portable component bundle, run this from the JR repository. A ZIP is an app bundle that runs on an existing host. It contains no boot image or guest image.

```sh
git archive --format=zip --prefix=jr-os-lite/ -o JR-OS-Lite-components.zip HEAD README.md docs scripts preview
```

## Incremental build path

ChromiumOS builds selected Portage packages in a board sysroot. Matching binpkgs can be reused instead of recompiling the full dependency graph. An authorized SDK host with a matching, persistent Skywalker sysroot can use `cros workon --board=skywalker start <package>`, then `cros build-packages --board=skywalker --jobs=1 <package>`. Recompose the image with `cros build-image` only after package integration. A clean pinned upstream base remains the comparison point. Generic ARM64 packages cannot replace missing Skywalker-specific dependencies. `cros deploy` can change a device root filesystem and is outside this project's device-testing path. [ChromiumOS Developer Guide](https://www.chromium.org/chromium-os/developer-library/guides/development/developer-guide/) · [Portage FAQ](https://www.chromium.org/chromium-os/developer-library/guides/portage/ebuild-faq/) · [cros deploy](https://www.chromium.org/chromium-os/developer-library/reference/tools/cros-deploy/)

The public GitHub repository can use standard x64 and ARM64 Ubuntu Actions runners at no compute charge. Both provide 4 vCPUs, 16 GB RAM, and 14 GB SSD according to GitHub. Both ran the native component tests. Neither provided usable KVM access to the test job or enough space for the complete ChromiumOS SDK and sysroot. An existing authorized Linux host with a prepared Skywalker sysroot is the remaining no-purchase path to composing the full image. [GitHub Actions runner specifications](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#choosing-github-hosted-runners) · [Validated jobs](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/46529895696)
