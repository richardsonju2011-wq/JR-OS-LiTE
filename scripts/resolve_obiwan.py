#!/usr/bin/env python3
"""Resolve source-pinned Obiwan overlay rules against a recorded target."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def resolve(target, rules):
    fw_config, sku = target["fw_config"], target["sku"]
    if any(type(value) is not int or not 0 <= value <= 0xFFFFFFFF
           for value in (fw_config, sku)):
        raise ValueError("FW_CONFIG and SKU must be unsigned 32-bit integers")
    if target["compatible"] != ["google,obiwan", "mediatek,mt8189"]:
        raise ValueError("expected the recorded Obiwan/MT8189 compatible list")
    selections = []
    mask = 0
    for rule in rules["rules"]:
        mask |= rule["mask"]
        selections.append({
            "overlay": rule["name"] + ".dtbo",
            "mask": f"0x{rule['mask']:08x}", "value": f"0x{rule['value']:08x}",
            "observed": f"0x{fw_config & rule['mask']:08x}",
            "selected": (fw_config & rule["mask"]) == rule["value"],
        })
    return {
        "sku": sku, "sku_hex": f"0x{sku:x}", "fw_config": fw_config,
        "fw_config_hex": f"0x{fw_config:08x}", "base": rules["base"],
        "source_revision": rules["source_revision"],
        "source_yaml_sha256": rules["source_sha256"],
        "decisions": selections,
        "selected_overlays": [item["overlay"] for item in selections if item["selected"]],
        "bits_outside_obiwan_overlay_masks": f"0x{fw_config & ~mask:08x}",
        "scope": "Overlay-rule resolution for the supplied observation. "
                 "SKU equality and family compatibility alone do not verify physical boot.",
        "external_boot": "blocked by current dev_boot_usb=0"
                         if target["dev_boot_usb"] == 0 else "requires remaining policy checks",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=ROOT / "hardware/build008-target.json")
    parser.add_argument("--rules", type=Path, default=ROOT / "hardware/obiwan-overlay-rules.json")
    args = parser.parse_args()
    try:
        print(json.dumps(resolve(json.loads(args.target.read_text(encoding="utf-8")),
                                 json.loads(args.rules.read_text(encoding="utf-8"))), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
