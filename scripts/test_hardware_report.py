"""Check evidence collection and unknown states using a disposable sysfs tree."""

import tempfile
from pathlib import Path
import unittest

from hardware_report import inventory, ancestors
from review_kernel import review
from check_readiness import assess, CHECKS


class HardwareEvidenceTests(unittest.TestCase):
    def test_storage_ancestor_driver_reveals_ufs_behind_scsi(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            host = root / "devices/platform/112b0000.ufshci"
            disk = host / "host0/target0/scsi-disk"
            disk.mkdir(parents=True)
            ufs = root / "bus/platform/drivers/ufshcd"
            ufs.mkdir(parents=True)
            try:
                (host / "driver").symlink_to(ufs, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"symlinks unavailable: {error}")
            result = ancestors(disk, root)
            self.assertEqual(result[0]["driver"], "ufshcd")
            self.assertEqual(result[0]["path"], "devices/platform/112b0000.ufshci")

    def test_unresolved_and_missing_release_evidence_blocks_completion(self):
        with tempfile.TemporaryDirectory() as directory:
            doc = {"checks": {name: {"status": "verified", "evidence": None}
                              for name in CHECKS}}
            result = assess(doc, Path(directory))
            self.assertFalse(result["release_reviews_complete"])
            self.assertTrue(all(value == "unresolved" for value in result["checks"].values()))
    def test_missing_evidence_does_not_become_a_hardware_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = inventory(root / "sys", root / "proc")
            self.assertIsNone(result["device_tree"]["compatible"])
            self.assertIsNone(result["storage"]["root_mount"])
            self.assertEqual(result["storage"]["block_devices"], [])
            self.assertIn("pending", result["functional_tests"])

    def test_reports_usb_and_internal_storage_separately(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, location in (("sda", "devices/usb1/host0/disk"),
                                   ("sdb", "devices/platform/ufs/disk")):
                block = root / "class/block" / name
                block.mkdir(parents=True)
                target = root / location
                target.mkdir(parents=True)
                try:
                    (block / "device").symlink_to(target, target_is_directory=True)
                except OSError as error:
                    self.skipTest(f"symlinks unavailable: {error}")
                (block / "ro").write_text("0")
                (block / "size").write_text("4096")
            result = inventory(root, root / "proc")
            self.assertEqual(result["storage"]["non_usb_block_devices"], ["sdb"])
            self.assertEqual(result["storage"]["block_devices"][0]["read_only"], "0")

    def test_kernel_review_distinguishes_missing_disabled_and_enabled(self):
        result = review(b"CONFIG_SECURITY=y\n# CONFIG_MODULE_SIG is not set\n")
        self.assertEqual(result["settings"]["CONFIG_SECURITY"]["value"], "y")
        self.assertEqual(result["settings"]["CONFIG_MODULE_SIG"]["value"], "n")
        self.assertEqual(result["settings"]["CONFIG_SECURITY_LOADPIN"]["value"], "unknown")
        self.assertIn("pending", result["security_review"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
