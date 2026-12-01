#!/usr/bin/env python3
"""Evaluate offline kernel prerequisites; never confer hardware qualification."""
import argparse
import hashlib
import json
from pathlib import Path
from review_kernel import review

REQUIRED = ("CONFIG_SECURITY", "CONFIG_SECURITY_APPARMOR", "CONFIG_SECURITY_YAMA",
            "CONFIG_SECURITY_DMESG_RESTRICT", "CONFIG_MODULE_SIG", "CONFIG_MODULE_SIG_FORCE",
            "CONFIG_STRICT_KERNEL_RWX", "CONFIG_STRICT_MODULE_RWX", "CONFIG_RANDOMIZE_BASE",
            "CONFIG_HARDENED_USERCOPY", "CONFIG_FORTIFY_SOURCE", "CONFIG_STACKPROTECTOR_STRONG")


def qualify(candidate, baseline=None):
    current = review(candidate)
    values = {key: value["value"] for key, value in current["settings"].items()}
    missing = [key for key in REQUIRED if values.get(key) != "y"]
    regressions = []
    if baseline is not None:
        stock = review(baseline)
        regressions = [key for key, item in stock["settings"].items()
                       if item["value"] == "y" and values.get(key) != "y"]
    return {"candidate_sha256": current["config_sha256"],
            "baseline_sha256": hashlib.sha256(baseline).hexdigest() if baseline else None,
            "missing_required": missing, "baseline_regressions": regressions,
            "offline_prerequisites_met": baseline is not None and not missing and not regressions,
            "deployment_qualified": False,
            "remaining": ["stock active-policy evidence", "corresponding-source and patch review",
                          "reviewed reproducible kernel rebuild", "runtime enforcement tests",
                          "target hardware qualification"],
            "scope": "JR Debian policy prerequisites, not universal Linux boot requirements. "
                     "A config pass never proves runtime enforcement or authorizes a physical trial."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    result = qualify(args.candidate.read_bytes(), args.baseline.read_bytes() if args.baseline else None)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["offline_prerequisites_met"] else 2)
