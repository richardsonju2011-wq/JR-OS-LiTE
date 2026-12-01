#!/usr/bin/env python3
"""Disable non-USB block controllers in a copy of an Obiwan device tree."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess


def get(blob, path, prop, kind="s"):
    command = ["fdtget", "-t", kind, str(blob), path, prop]
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def nodes(blob, path="/"):
    yield path
    children = subprocess.check_output(["fdtget", "-l", str(blob), path], text=True)
    for child in children.splitlines():
        yield from nodes(blob, path.rstrip("/") + "/" + child)


def block_controller(path, compatible):
    name = path.rsplit("/", 1)[-1].lower()
    controller_name = name.split("@", 1)[0] in ("mmc", "sdhci", "msdc", "ufs",
                                               "ufshci", "nvme", "pcie", "pci")
    matches = ("-mmc", "-sdhci", "-ufshci", "-pcie", "pci-host-", "nvme")
    return controller_name or any(token in compatible.lower() for token in matches)


def isolate(source, output):
    if source.is_symlink() or not source.is_file():
        raise ValueError("input must be a regular DTB file")
    compatibility = get(source, "/", "compatible").split()
    if "google,obiwan" not in compatibility or "mediatek,mt8189" not in compatibility:
        raise ValueError("expected the MT8189 Obiwan base device tree")
    with output.open("xb") as target, source.open("rb") as original:
        shutil.copyfileobj(original, target)
    changed = []
    for path in list(nodes(output)):
        compatible = get(output, path, "compatible")
        if block_controller(path, compatible):
            subprocess.run(["fdtput", "-t", "s", str(output), path, "status", "disabled"],
                           check=True)
            changed.append({"path": path, "compatible": compatible,
                            "status": get(output, path, "status")})
    if not changed or any(item["status"] != "disabled" for item in changed):
        raise ValueError("DT isolation was not verified")
    return {"compatible": compatibility, "disabled_controllers": changed,
            "scope": "offline DT status checks; physical isolation remains unverified"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(isolate(args.input, args.output), indent=2))


if __name__ == "__main__":
    main()
