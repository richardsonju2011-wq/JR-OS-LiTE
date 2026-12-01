#!/usr/bin/env python3
"""Summarize documented release reviews, treating missing evidence as unresolved."""

import argparse
import hashlib
import json
from pathlib import Path

CHECKS = ("exact_sku_and_revision", "fit_configuration_and_overlays",
          "kernel_security_and_sources", "existing_firmware_key_policy",
          "internal_storage_isolation", "target_hardware_diagnostics")


def assess(document, directory):
    checks = document.get("checks", {})
    results = {}
    for name in CHECKS:
        item = checks.get(name, {})
        status = item.get("status", "pending")
        evidence = item.get("evidence")
        result = "unresolved"
        if status == "failed":
            result = "failed"
        elif status == "verified" and isinstance(evidence, dict):
            filename, expected = evidence.get("path"), evidence.get("sha256")
            if isinstance(filename, str) and isinstance(expected, str):
                path = (directory / filename).resolve()
                if path.is_relative_to(directory.resolve()) and path.is_file():
                    if hashlib.sha256(path.read_bytes()).hexdigest() == expected.lower():
                        result = "documented"
        results[name] = result
    return {
        "target": document.get("target", "unknown"),
        "release_reviews_complete": all(value == "documented" for value in results.values()),
        "checks": results,
        "scope": "Evidence integrity only. Review conclusions require the named hardware "
                 "and security evaluations; this command does not authorize disk writes.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    args = parser.parse_args()
    try:
        result = assess(json.loads(args.review.read_text(encoding="utf-8")),
                        args.review.resolve().parent)
        print(json.dumps(result, indent=2))
        return 0 if result["release_reviews_complete"] else 2
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
