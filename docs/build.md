# Host build and acceptance criteria

Use a separate Linux build host with a synced public ChromiumOS checkout and the ChromiumOS SDK prerequisites. The package command performs board setup when needed. The wrapper uses the checkout's Chromite executable, selects Chromium and requests the base image with the upstream default root filesystem verification. It inherits the checkout's signing configuration. [ChromiumOS Developer Guide](https://www.chromium.org/chromium-os/developer-library/guides/development/developer-guide/), [Chromite package command](https://chromium.googlesource.com/chromiumos/chromite/+/f9cea6c8ec625d2e85b8e132bd17a39f9a09db53/cli/cros/cros_build_packages.py)

```sh
python3 scripts/build.py --checkout /path/to/chromiumos
python3 scripts/build.py --checkout /path/to/chromiumos --execute
```

The first command prints the plan without invoking upstream tools. The second runs on the host and stops on the first upstream failure. The expected output location on success is `src/build/images/skywalker/latest/` in the upstream checkout. The result is an upstream base image. JR branding and the preview remain separate browser assets. The JSON runtime policy records JR design requirements and does not configure upstream runtime services.

Before publishing an image, capture the resolved public manifest with `repo manifest -r`, record build logs and checksums, and review the image package inventory for restricted dependencies, Android services, and development packages. Check that root filesystem verification is enabled and record the signing chain independently of stock firmware acceptance. A public overlay alone does not establish that all board dependencies can be fetched or redistributed.

For external boot, first demonstrate a supported boot route that preserves the requested firmware security posture and leaves internal storage unmounted or read-only from early boot through shutdown. Advance the graphical installer only after an external-target backend can identify the boot medium and exclude internal storage and the running boot medium across enumeration changes. Test that backend on disposable virtual disks before using any physical media.

For desktop integration, start with the upstream ChromiumOS session and apply JR branding there. Compare idle CPU and memory, service counts and wakeups against the matching upstream baseline. Keep JR additions free of autostart services until measurements justify them.
