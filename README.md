# JR OS Lite · Build 002

JR OS Lite targets the Lenovo Chromebook 100e Gen 5 MTK with a ChromiumOS base. The target is Skywalker / Obiwan Rev 3, MediaTek MT8189 ARM64.

Build 002 preserves the Build 001 history and adds a pinned Linux build pipeline and a read-only image inspector. Component tests cover the build wrapper and synthetic GPT images. Compiling a full Skywalker image and testing it on the Chromebook are pending.

| Area | Status |
| --- | --- |
| ChromiumOS | Pinned public snapshot, job-limited build wrapper, build logs and structural image inspection |
| JR desktop | Browser preview from Build 001, with Try JR OS and Install JR OS screens |
| Graphics and peripherals | Upstream board configuration identified, on-device tests pending |
| Android | Off in the preview, with no JR runtime service. AOSP guest feasibility is still open |
| Live USB and installation | External boot, internal-storage isolation and installer backend pending |

## Preview and component tests

Serve the Build 001 browser preview locally, then open `http://127.0.0.1:8010`.

```sh
python3 -m http.server --bind 127.0.0.1 --directory preview 8010
```

Run the validation workflow commands with Python and Node.js.

```sh
python3 -B scripts/validate.py
python3 -B scripts/test_inspect_image.py
node --check preview/preview.js
node scripts/check-preview.cjs
```

## Build an upstream base image

```sh
python3 -B scripts/build.py --checkout /path/to/chromiumos --jobs 2
```

See [host setup, execution and acceptance criteria](docs/build.md), [hardware findings](docs/hardware.md), and [Android runtime investigation](docs/android.md).
