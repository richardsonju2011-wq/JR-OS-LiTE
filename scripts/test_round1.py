"""Guard exact controller matching and metadata-only collector execution."""
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import unittest
from check_storage_mapping import compare
from qualify_kernel import qualify, REQUIRED

ROOT = Path(__file__).resolve().parents[1]


class RoundOneTests(unittest.TestCase):
    def setUp(self):
        folder = ROOT / "hardware/build011-round1"
        self.observed = json.loads((folder / "observations.json").read_text())
        self.isolation = json.loads((folder / "candidate-isolation.json").read_text())

    def test_exact_ufs_match_does_not_qualify_physical_isolation(self):
        result = compare(self.observed, self.isolation)
        self.assertTrue(result["matched_controller_disabled_offline"])
        self.assertFalse(result["physical_isolation_qualified"])

    def test_wrong_binding_or_enabled_node_fails(self):
        self.isolation["disabled_controllers"][2]["status"] = "okay"
        self.assertFalse(compare(self.observed, self.isolation)["matched_controller_disabled_offline"])
        self.isolation["disabled_controllers"][2]["status"] = "disabled"
        self.observed["internal_storage"]["compatible"] = "mediatek,other-ufshci"
        self.assertFalse(compare(self.observed, self.isolation)["matched_controller_disabled_offline"])

    def test_runtime_lsm_gap_blocks_otherwise_passing_config(self):
        config = "\n".join(f"{flag}=y" for flag in REQUIRED).encode()
        result = qualify(config, config, self.observed)
        gaps = [item["observed_stock_lsm"] for item in result["observed_stock_lsm_candidate_gaps"]]
        self.assertIn("loadpin", gaps)
        self.assertIn("safesetid", gaps)
        self.assertFalse(result["offline_prerequisites_met"])

    @unittest.skipUnless(platform.system() == "Linux", "requires Linux metadata and shell")
    def test_collectors_do_not_invoke_probe_or_service_tools(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "unexpected-probe"
            for tool in ("crossystem", "flashrom", "futility", "cros_config", "device_management_client", "sudo"):
                trap = root / tool
                trap.write_text(f"#!/bin/sh\nprintf '%s\\n' '{tool}' >> '{marker}'\nexit 99\n")
                trap.chmod(0o755)
            env = {**os.environ, "PATH": str(root) + os.pathsep + os.environ["PATH"]}
            for script in ("collect_hardware_qualification.sh", "collect_boot_policy.sh"):
                with self.subTest(script=script):
                    subprocess.run(["sh", str(ROOT / "scripts" / script)], env=env,
                                   capture_output=True, text=True, timeout=20, check=True)
                    self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
