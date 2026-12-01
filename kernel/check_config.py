#!/usr/bin/env python3
"""Require resolved protections and disclose all reference-config changes."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from qualify_kernel import qualify, REQUIRED, LSM_CONFIG


def values(data):
    result = {}
    for line in data.decode().splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            key, value = line.split("=", 1)
            result[key] = value
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            result[line[2:-11]] = "n"
    return result


def check(reference, candidate):
    before, after = values(reference), values(candidate)
    required = set(REQUIRED) | set(LSM_CONFIG.values()) | {
        "CONFIG_SECURITY_LOADPIN_ENFORCE", "CONFIG_MODULE_SIG_ALL", "CONFIG_IKCONFIG",
        "CONFIG_SECURITY_CHROMIUMOS_NO_SYMLINK_MOUNT", "CONFIG_DEBUG_INFO_BTF",
        "CONFIG_EXT4_FS", "CONFIG_VIRTIO_BLK", "CONFIG_SERIAL_AMBA_PL011_CONSOLE"}
    missing = {key: after.get(key, "unknown") for key in sorted(required) if after.get(key) != "y"}
    if missing:
        raise ValueError("resolved required settings failed: " + json.dumps(missing))
    return {"required_settings": {key: after[key] for key in sorted(required)},
            "changes": {key: {"reference": before.get(key, "unknown"), "jr": after.get(key, "unknown")}
                        for key in sorted(before.keys() | after.keys()) if before.get(key) != after.get(key)},
            "scope": "Kconfig-resolved public MediaTek reference, not an exact stock build. "
                     "Compiled support and config checks do not prove enforcement or hardware compatibility."}


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_bytes()), indent=2))
