# JR OS Lite · Build 001

Build 001 starts a ChromiumOS-based project for the Lenovo Chromebook 100e Gen 5 MTK, targeting Skywalker / Obiwan Rev 3 and MediaTek MT8189 ARM64. This milestone is a source scaffold and browser preview.

| Area | Implemented in Build 001 | Pending |
| --- | --- | --- |
| ChromiumOS | Skywalker target profile and host wrapper for an upstream base image | Pinned public manifest, full build and artifact inspection |
| Desktop | JR branding and interactive Try JR OS and Install JR OS preview screens | Integration into the ChromiumOS desktop and idle CPU, memory and wakeup measurements |
| Graphics | Upstream board defaults | On-device display, compositor and GPU acceleration validation |
| Android | Off in the JR preview, with zero JR runtime services | ARM64 runtime compatibility, explicit start/stop and resource reclamation |
| USB and installation | Browser navigation and an installation status screen | Supported external boot, live session integration and a graphical installer backend |

The repository contains no disk-writing or firmware tooling. The wrapper builds on a separate Linux host. Build 001's hardware workflow keeps Chromebook internal storage untouched.

## Preview and validate

Serve the preview locally, then open `http://127.0.0.1:8010`.

```sh
python3 -m http.server --bind 127.0.0.1 --directory preview 8010
```

Run the same scaffold checks as GitHub Actions.

```sh
python3 -B scripts/validate.py
node --check preview/preview.js
node scripts/check-preview.cjs
```

## Plan a build

```sh
python3 scripts/build.py --checkout /path/to/chromiumos
```

See [host build and acceptance criteria](docs/build.md), [hardware findings](docs/hardware.md) and [Android runtime investigation](docs/android.md).
