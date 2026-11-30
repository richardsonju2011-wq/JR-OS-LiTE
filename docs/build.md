# Skywalker base build

Build 002 targets public ChromiumOS snapshot 89130, manifest commit `87429e3b36a337391ad4bd02c58535f3393bf1d3`. The wrapper checks the current manifest Git revision, checks each default-group project against that snapshot, and rejects local manifests and project changes. The built image uses the pinned Chromite defaults for root filesystem verification and signing. [Pinned manifest](https://chromium.googlesource.com/chromiumos/manifest/+/87429e3b36a337391ad4bd02c58535f3393bf1d3/snapshot.xml) · [Chromite image command](https://chromium.googlesource.com/chromiumos/chromite/+/0ebfdd6bf627b1b3b3f3c9a60a4163e4f3785c9e/cli/cros/cros_build_image.py)

## Build host

Use an authorized x86-64 Linux builder with SDK chroot and mount permissions, depot_tools and `repo`, and access to public upstream source and dependencies. Ubuntu 22.04 is the officially supported development distribution. The wrapper requires at least 32 GB RAM and 200 GB free on the checkout filesystem at build time. Aim for 64 GB RAM and 500 GB of free SSD space when setting up a new checkout. The build preflight checks logical CPUs and available RAM before accepting the requested job count. Compiler memory can still vary between packages. Start at one or two jobs and adjust from measured host usage. [Developer guide](https://www.chromium.org/chromium-os/developer-library/guides/development/developer-guide/#prerequisites) · [Hardware requirements](https://www.chromium.org/chromium-os/developer-library/getting-started/hardware-requirements/) · [Development environment](https://www.chromium.org/chromium-os/developer-library/getting-started/development-environment/)

Standard GitHub Actions is suitable for running the component tests. Its standard runner disk and six-hour job limit are insufficient for this build. Codespaces also falls below the recommended free disk space. Use an existing authorized lab, community, or personal Linux builder that meets the requirements. No suitable machine has been identified for this project. [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) · [Actions limits](https://docs.github.com/en/actions/reference/limits) · [Codespaces machine types](https://docs.github.com/en/codespaces/about-codespaces/what-are-codespaces)

## Checkout and build

From a new directory dedicated to the public ChromiumOS checkout, run the following with `repo` on PATH. Choose the sync concurrency based on available resources.

```sh
repo init -u https://chromium.googlesource.com/chromiumos/manifest \
  -b 87429e3b36a337391ad4bd02c58535f3393bf1d3 \
  --manifest-upstream-branch=refs/heads/stable -m snapshot.xml -g default
repo sync -j2
```

From the separate JR OS Lite repository, print the plan first, then run it on the Linux builder.

```sh
python3 -B scripts/build.py --checkout /path/to/chromiumos --jobs 2
python3 -B scripts/build.py --checkout /path/to/chromiumos --jobs 2 --execute
```

Each execution writes a new directory under `src/build/jr-os-lite/` in the ChromiumOS checkout. It records the resolved manifest, host resources, job limit, package and image logs, and an image report after both upstream commands and GPT checks succeed. The raw image is under the run's `images/skywalker/` directory. The same read-only inspection is available separately.

```sh
python3 -B scripts/inspect_image.py /path/to/chromiumos_base_image.bin
sha256sum /path/to/chromiumos_base_image.bin
```

The inspector checks standard GPT metadata and the ChromeOS A-slot layout and computes SHA-256 for a regular image file. Inspect the kernel/FIT, actual root filesystem verification state, signing chain, and package inventory separately. Review licensing, firmware dependencies, and Android services before redistribution. Android, JR branding, and an installer still require image integration.

## External boot acceptance

Before writing physical media, confirm an approved boot path compatible with the Chromebook's current firmware and signing policy. Demonstrate early-boot isolation of internal storage, including firmware handoff, stateful setup, session, and shutdown. Obtain separate approval for any physical disk write. Advance the installer only after its backend can exclude internal storage and the boot medium across device enumeration changes. Test installation using disposable virtual disks first.

For desktop integration, use the upstream session as a measured baseline. Compare idle CPU, memory, service count, and wakeups before and after integrating JR branding. Record actual device results in the hardware compatibility notes.
