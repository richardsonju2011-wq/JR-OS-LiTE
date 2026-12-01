#!/usr/bin/env python3
"""Assess a supplied Linux inventory; never certify firmware or earlier stages."""
import argparse
import json
from pathlib import Path


def assess(report):
    storage = report.get("storage", {})
    blocks = storage.get("block_devices", [])
    root = storage.get("root_mount") or {}
    unexpected = [item.get("name", "unknown") for item in blocks
                  if item.get("usb_ancestor") is not True]
    observed = bool(blocks) and root.get("usb_ancestor") is True and not unexpected
    return {"linux_inventory_consistent_with_isolation": observed,
            "unexpected_or_unknown_bus_devices": unexpected,
            "root_usb_ancestry_observed": root.get("usb_ancestor") is True,
            "physical_isolation_qualified": False,
            "scope": "Assessment of supplied metadata only. Raw provenance, actual controller "
                     "mapping, final DT, firmware and early boot still require review."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    result = assess(json.loads(parser.parse_args().inventory.read_text()))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["linux_inventory_consistent_with_isolation"] else 2)
