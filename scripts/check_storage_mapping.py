#!/usr/bin/env python3
"""Compare reported UFS identity with a published final-DT isolation report."""
import argparse
import hashlib
import json
from pathlib import Path


def compare(observations, isolation):
    storage = observations["internal_storage"]
    expected_sysfs = "/sys/devices/platform/soc/112b0000.ufshci"
    expected_dtb = "/soc/ufshci@112b0000"
    # This mapping is specific to this reported platform bus/address. Fail closed
    # for different host drivers, addresses or bindings; never guess other buses.
    identity = (storage.get("controller_sysfs") == expected_sysfs
                and storage.get("controller_driver") == "ufshcd-mtk"
                and storage.get("compatible") == "mediatek,mt8183-ufshci")
    matches = [item for item in isolation.get("disabled_controllers", [])
               if item.get("path") == expected_dtb]
    disabled = identity and len(matches) == 1 and (
        matches[0].get("status") == "disabled"
        and storage["compatible"] in matches[0].get("compatible", "").split())
    return {"reported_controller_identity_matches": identity,
            "candidate_dt_path": expected_dtb,
            "matched_controller_disabled_offline": disabled,
            "physical_isolation_qualified": False,
            "scope": "Reported live bus/address/binding matched to a published compiled-DT report. "
                     "Does not inspect firmware, kernel probe paths, early boot or physical execution."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    parser.add_argument("isolation", type=Path)
    args = parser.parse_args()
    result = compare(json.loads(args.observations.read_text()), json.loads(args.isolation.read_text()))
    result["isolation_report_sha256"] = hashlib.sha256(args.isolation.read_bytes()).hexdigest()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["matched_controller_disabled_offline"] else 2)
