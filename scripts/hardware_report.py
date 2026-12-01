#!/usr/bin/env python3
"""Read Linux hardware inventory without opening block, input, audio or DRM devices."""

import argparse
import json
from pathlib import Path
import platform

LIMIT = 64 * 1024


def read(path, limit=LIMIT):
    try:
        with path.open("rb") as stream:
            data = stream.read(limit + 1)
        if len(data) > limit:
            return None
        return data.replace(b"\0", b" ").decode("utf-8", "replace").strip()
    except OSError:
        return None


def driver(path):
    link = path / "device/driver"
    return link.resolve().name if link.is_symlink() else None


def ancestors(path, sysfs):
    """Report controller drivers, including UFS behind the SCSI disk driver."""
    boundary = sysfs.resolve()
    node = path.resolve()
    result = []
    while node.is_relative_to(boundary) and node != boundary:
        link = node / "driver"
        if link.is_symlink():
            result.append({"path": str(node.relative_to(boundary)),
                           "driver": link.resolve().name,
                           "compatible": read(node / "of_node/compatible")})
        node = node.parent
    return result


def inventory(sysfs=Path("/sys"), proc=Path("/proc")):
    blocks = []
    for node in sorted((sysfs / "class/block").glob("*")):
        if (node / "partition").exists() or node.name.startswith(("loop", "ram", "zram")):
            continue
        location = str((node / "device").resolve())
        blocks.append({
            "name": node.name, "size_sectors": read(node / "size"),
            "major_minor": read(node / "dev"),
            "read_only": read(node / "ro"), "removable": read(node / "removable"),
            "driver": driver(node), "usb_ancestor": "/usb" in location,
            "device_path": location,
            "controller_ancestry": ancestors(node / "device", sysfs),
        })
    root_mount = None
    for line in (read(proc / "self/mountinfo") or "").splitlines():
        fields = line.split()
        if len(fields) > 5 and fields[4] == "/":
            root_mount = {"major_minor": fields[2], "options": fields[5]}
            device = sysfs / "dev/block" / fields[2]
            root_mount["sysfs_path"] = str(device.resolve()) if device.exists() else None
            root_mount["usb_ancestor"] = "/usb" in str(device.resolve()) if device.exists() else None
    storage = {
        "scope": "Linux inventory at collection time, excluding firmware and earlier boot",
        "block_devices": blocks, "root_mount": root_mount,
        "non_usb_block_devices": [item["name"] for item in blocks if not item["usb_ancestor"]],
    }
    displays = []
    for node in sorted((sysfs / "class/drm").glob("*")):
        if (node / "status").is_file():
            displays.append({"connector": node.name, "status": read(node / "status"),
                             "modes": (read(node / "modes") or "").splitlines()})
    graphics = [{"node": node.name, "driver": driver(node)}
                for node in sorted((sysfs / "class/drm").glob("renderD*"))]
    networks = []
    for node in sorted((sysfs / "class/net").glob("*")):
        if node.name == "lo":
            continue
        networks.append({"interface": node.name, "driver": driver(node),
                         "wireless": (node / "wireless").is_dir(),
                         "operstate": read(node / "operstate")})
    power = []
    for node in sorted((sysfs / "class/power_supply").glob("*")):
        fields = ("type", "status", "capacity", "voltage_now", "current_now",
                  "energy_now", "energy_full", "charge_now", "charge_full", "temp")
        power.append({"name": node.name, **{key: read(node / key) for key in fields}})
    thermal = [{"zone": node.name, "type": read(node / "type"), "millidegrees_c": read(node / "temp")}
               for node in sorted((sysfs / "class/thermal").glob("thermal_zone*"))]
    inputs = [{"name": read(node / "name"), "driver": driver(node)}
              for node in sorted((sysfs / "class/input").glob("input*"))]
    return {
        "format": "jr-hardware-inventory-v1",
        "machine": platform.machine(), "kernel": platform.release(),
        "device_tree": {key: read(sysfs / "firmware/devicetree/base" / key)
                        for key in ("model", "compatible")},
        "storage": storage, "display": displays, "gpu_render_nodes": graphics,
        "network": networks,
        "bluetooth": [{"adapter": node.name, "driver": driver(node)}
                      for node in sorted((sysfs / "class/bluetooth").glob("hci*"))],
        "audio_cards": read(proc / "asound/cards"),
        "input": inputs, "power": power, "thermal": thermal,
        "functional_tests": "manual tests pending; inventory does not establish functionality",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(inventory(), indent=2))


if __name__ == "__main__":
    main()
