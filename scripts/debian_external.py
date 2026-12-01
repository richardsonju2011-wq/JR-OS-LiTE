#!/usr/bin/env python3
"""Compose a regular-file Depthcharge disk candidate from reviewed inputs."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import tempfile

from inspect_image import inspect_image

SECTOR = 512
START = 2048
KERNEL_SECTORS = 64 * 1024**2 // SECTOR
ROOT_TOKEN = "root=PARTUUID=%U/PARTNROFF=1"


def regular_file(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or not info.st_size:
        raise ValueError(f"expected a nonempty regular file: {path}")
    return path.resolve(strict=True)


def verify_root_option(config):
    tokens = config.split()
    roots = [token for token in tokens if token.startswith("root=")]
    if roots != [ROOT_TOKEN] or "rootwait" not in tokens:
        raise ValueError(f"signed kernel must use {ROOT_TOKEN} and rootwait")


def run(*args, **options):
    if not options.get("capture_output"):
        options.setdefault("stdout", sys.stderr)
    return subprocess.run(args, check=True, **options)


def compose(root, kernel, key, output, root_mib):
    if platform.system() != "Linux":
        raise ValueError("use a Linux host with cgpt, vboot-kernel-utils and e2fsprogs")
    kernel = regular_file(kernel)
    key = regular_file(key)
    root = root.resolve(strict=True)
    output = output.parent.resolve(strict=True) / output.name
    if (not root.is_dir() or root == Path("/") or output.is_relative_to(root)
            or not (root / "usr/share/jr-os-lite/desktop.py").is_file()
            or not (root / "usr/lib/systemd/systemd").is_file()):
        raise ValueError("provide a staged JR Debian tree and an output outside that tree")
    if output.suffix != ".img" or os.path.lexists(output):
        raise ValueError("the output must be a new regular .img file")
    if not 768 <= root_mib <= 4096:
        raise ValueError("choose an ext4 size from 768 through 4096 MiB")
    limit = KERNEL_SECTORS * SECTOR
    if kernel.stat().st_size > limit:
        raise ValueError("signed kernel exceeds the 64 MiB partition")
    run("vbutil_kernel", "--verify", str(kernel), "--signpubkey", str(key))
    config = run("futility", "dump_kernel_config", str(kernel),
                 capture_output=True, text=True).stdout
    verify_root_option(config)

    root_sectors = root_mib * 1024**2 // SECTOR
    root_start = START + KERNEL_SECTORS
    disk_sectors = root_start + root_sectors + START
    # Keep all writes on newly created regular files within the chosen directory.
    with tempfile.TemporaryDirectory(prefix=".jr-external-", dir=output.parent) as directory:
        stage = Path(directory)
        image = stage / "disk.img"
        fs = stage / "root.ext4"
        with fs.open("xb") as stream:
            stream.truncate(root_sectors * SECTOR)
        run("mkfs.ext4", "-q", "-F", "-L", "JR-ROOT", "-d", str(root), str(fs))
        with image.open("xb") as stream:
            stream.truncate(disk_sectors * SECTOR)
        run("cgpt", "create", str(image))
        run("cgpt", "add", "-i", "2", "-b", str(START), "-s", str(KERNEL_SECTORS),
            "-t", "kernel", "-l", "KERN-A", "-P", "1", "-T", "1", "-S", "0", str(image))
        run("cgpt", "add", "-i", "3", "-b", str(root_start), "-s", str(root_sectors),
            "-t", "rootfs", "-l", "ROOT-A", str(image))
        run("cgpt", "boot", "-p", str(image))
        with image.open("r+b") as disk:
            for position, source in ((START, kernel), (root_start, fs)):
                disk.seek(position * SECTOR)
                with source.open("rb") as payload:
                    shutil.copyfileobj(payload, disk, 1024**2)
            disk.flush()
            os.fsync(disk.fileno())
        report = inspect_image(image)
        os.link(image, output)
    report.update(image=str(output), status="unbooted-depthcharge-candidate",
                  key_sha256=hashlib.sha256(key.read_bytes()).hexdigest())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--signed-kernel", required=True, type=Path)
    parser.add_argument("--public-key", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--root-mib", type=int, default=1536)
    args = parser.parse_args()
    try:
        print(json.dumps(compose(args.root, args.signed_kernel, args.public_key,
                                 args.output, args.root_mib), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
