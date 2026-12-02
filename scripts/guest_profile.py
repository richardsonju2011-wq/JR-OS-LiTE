#!/usr/bin/env python3
"""Verify prepared ARM64 AOSP artifacts and emit a JR crosvm desktop profile."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import stat

from inspect_image import open_image_read_only


def checked_asset(directory, entry, image_type):
    if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
        raise ValueError(f"{image_type} requires a path and SHA-256")
    if not isinstance(entry["path"], str) or not entry["path"]:
        raise ValueError(f"{image_type} requires a nonempty path")
    expected = entry["sha256"]
    if not isinstance(expected, str) or not re.fullmatch("[a-fA-F0-9]{64}", expected):
        raise ValueError(f"{image_type} SHA-256 must have 64 hexadecimal digits")
    path = directory / entry["path"]
    if os.name == "nt" and path.drive.startswith(("\\\\.\\", "\\\\?\\")):
        raise ValueError(f"{image_type} must be a regular file")
    initial = path.lstat()
    if not stat.S_ISREG(initial.st_mode) or not initial.st_size:
        raise ValueError(f"{image_type} must be a nonempty regular file")

    with open(path, "rb", opener=open_image_read_only) as stream:
        before = os.fstat(stream.fileno())
        if not os.path.samestat(initial, before):
            raise ValueError(f"{image_type} changed while opening")
        header = stream.read(64)
        if image_type == "kernel" and header[56:60] != b"ARM\x64":
            raise ValueError("kernel must be an uncompressed ARM64 Linux Image")
        if image_type == "disk":
            signature = int.from_bytes(header[:4], "little")
            if (before.st_size % 512 or header.startswith((b"QFI\xfb", b"composite_disk\x1d"))
                    or signature in (0xED26FF3A, 0xFD2FB528)
                    or 0x184D2A50 <= signature <= 0x184D2A5F):
                raise ValueError("guest disks must be sector-aligned raw files")
        digest = hashlib.sha256(header)
        while block := stream.read(1024 * 1024):
            digest.update(block)
        after = os.fstat(stream.fileno())
    if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns):
        raise ValueError(f"{image_type} changed during validation")
    if digest.hexdigest() != expected.lower():
        raise ValueError(f"{image_type} SHA-256 mismatch: {path}")
    return str(path.resolve(strict=True))


def make_profile(directory, manifest):
    if not isinstance(manifest, dict):
        raise ValueError("expected a JSON artifact manifest")
    required = {"aosp_build", "kernel", "initrd", "disks", "kernel_params"}
    if set(manifest) != required:
        raise ValueError("manifest requires aosp_build, kernel, initrd, disks and kernel_params")
    build = manifest["aosp_build"]
    params = manifest["kernel_params"]
    disks = manifest["disks"]
    if not isinstance(build, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,100}", build):
        raise ValueError("provide the AOSP build ID or source revision")
    if not isinstance(params, str) or not 1 <= len(params) <= 2048 or not params.isprintable():
        raise ValueError("provide the prepared guest kernel command line")
    if not isinstance(disks, list) or not 1 <= len(disks) <= 8:
        raise ValueError("list one to eight raw guest disks in boot order")

    return {
        "kernel": checked_asset(directory, manifest["kernel"], "kernel"),
        "initrd": checked_asset(directory, manifest["initrd"], "initrd"),
        "disks": [checked_asset(directory, disk, "disk") for disk in disks],
        "kernel_params": params,
        "memory_mib": 1024,
        "cpus": 1,
    }


def probe_host():
    result = {"system": platform.system(), "arch": platform.machine(),
              "kvm_api_version": None, "drm_render_drivers": {},
              "kvm_device_exists": Path('/dev/kvm').exists(),
              "kvm_rw_access": os.access('/dev/kvm', os.R_OK | os.W_OK),
              "kvm_error": None}
    if result["system"] != "Linux":
        return result
    import fcntl

    try:
        with Path("/dev/kvm").open("rb") as device:
            if stat.S_ISCHR(os.fstat(device.fileno()).st_mode):
                result["kvm_api_version"] = fcntl.ioctl(device, 0xAE00)
    except OSError as error:
        result['kvm_error'] = type(error).__name__
    for node in Path("/sys/class/drm").glob("renderD*"):
        link = node / "device/driver"
        if link.is_symlink():
            result["drm_render_drivers"][node.name] = link.resolve().name
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selectors = parser.add_mutually_exclusive_group(required=True)
    selectors.add_argument("--manifest", type=Path)
    selectors.add_argument("--probe-host", action="store_true")
    args = parser.parse_args()
    try:
        if args.probe_host:
            result = probe_host()
        else:
            if args.manifest.stat().st_size > 64 * 1024:
                raise ValueError("manifest exceeds 64 KiB")
            result = make_profile(args.manifest.resolve().parent, json.loads(
                args.manifest.read_text(encoding="utf-8")))
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
