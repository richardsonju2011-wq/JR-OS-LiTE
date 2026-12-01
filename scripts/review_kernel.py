#!/usr/bin/env python3
"""Report kernel hardening settings for review without changing the configuration."""

import argparse
import hashlib
import json
from pathlib import Path
import re

SETTINGS = {
    "CONFIG_SECURITY": "LSM framework",
    "CONFIG_SECURITY_APPARMOR": "Debian application confinement support",
    "CONFIG_SECURITY_YAMA": "ptrace restrictions",
    "CONFIG_SECURITY_LOADPIN": "module and firmware source restrictions",
    "CONFIG_SECURITY_CHROMIUMOS": "ChromeOS-specific kernel policies",
    "CONFIG_SECURITY_LANDLOCK": "Landlock sandboxing capability",
    "CONFIG_SECURITY_SAFESETID": "setuid/setgid transition restrictions",
    "CONFIG_SECURITY_SELINUX": "SELinux capability",
    "CONFIG_BPF_LSM": "BPF LSM capability",
    "CONFIG_SECURITY_DMESG_RESTRICT": "kernel log restrictions",
    "CONFIG_STRICT_KERNEL_RWX": "kernel memory permissions",
    "CONFIG_STRICT_MODULE_RWX": "module memory permissions",
    "CONFIG_RANDOMIZE_BASE": "kernel address randomization",
    "CONFIG_HARDENED_USERCOPY": "bounds checks for userspace copies",
    "CONFIG_FORTIFY_SOURCE": "compiler-assisted memory bounds checking",
    "CONFIG_STACKPROTECTOR_STRONG": "stack corruption detection",
    "CONFIG_MODULE_SIG": "module signature verification capability",
    "CONFIG_MODULE_SIG_FORCE": "enforced module signatures",
    "CONFIG_BLK_DEV_INITRD": "initial ramdisk support",
    "CONFIG_DEVTMPFS": "Linux device filesystem",
}


def review(data):
    text = data.decode("utf-8")
    values = {}
    for line in text.splitlines():
        match = re.fullmatch(r"(CONFIG_[A-Z0-9_]+)=(.*)", line)
        disabled = re.fullmatch(r"# (CONFIG_[A-Z0-9_]+) is not set", line)
        if match:
            values[match[1]] = match[2]
        elif disabled:
            values[disabled[1]] = "n"
    if not values:
        raise ValueError("expected a kernel .config")
    settings = {key: {"purpose": purpose, "value": values.get(key, "unknown")}
                for key, purpose in SETTINGS.items()}
    return {
        "format": "jr-kernel-review-v1", "config_sha256": hashlib.sha256(data).hexdigest(),
        "settings": settings,
        "default_lsm": values.get("CONFIG_LSM", "unknown"),
        "security_review": "pending human review against the current device baseline",
        "notes": "A compiled feature alone does not prove runtime enforcement. "
                 "These review points do not each constitute a universal boot requirement.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    try:
        data = args.config.read_bytes()
        if len(data) > 2 * 1024**2:
            raise ValueError("kernel config exceeds 2 MiB")
        print(json.dumps(review(data), indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
