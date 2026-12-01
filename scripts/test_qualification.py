import unittest
from qualify_kernel import qualify, REQUIRED
from assess_isolation import assess


class QualificationTests(unittest.TestCase):
    def test_unknown_inventory_never_passes(self):
        self.assertFalse(assess({})["linux_inventory_consistent_with_isolation"])

    def test_usb_root_does_not_hide_internal_disk(self):
        result = assess({"storage": {"root_mount": {"usb_ancestor": True},
                        "block_devices": [{"name": "sda", "usb_ancestor": False}]}})
        self.assertEqual(result["unexpected_or_unknown_bus_devices"], ["sda"])
        self.assertFalse(result["linux_inventory_consistent_with_isolation"])

    def test_usb_inventory_never_qualifies_physical_path(self):
        result = assess({"storage": {"root_mount": {"usb_ancestor": True},
                        "block_devices": [{"name": "sdb", "usb_ancestor": True}]}})
        self.assertTrue(result["linux_inventory_consistent_with_isolation"])
        self.assertFalse(result["physical_isolation_qualified"])

    def test_missing_baseline_and_disabled_signature_cannot_pass(self):
        result = qualify(b"CONFIG_SECURITY=y\n# CONFIG_MODULE_SIG is not set\n")
        self.assertFalse(result["offline_prerequisites_met"])
        self.assertIn("CONFIG_MODULE_SIG", result["missing_required"])

    def test_config_pass_never_qualifies_deployment(self):
        config = "\n".join(f"{key}=y" for key in REQUIRED).encode()
        result = qualify(config, config)
        self.assertTrue(result["offline_prerequisites_met"])
        self.assertFalse(result["deployment_qualified"])

    def test_enabled_stock_security_regression_blocks(self):
        config = "\n".join(f"{key}=y" for key in REQUIRED).encode()
        result = qualify(config, config + b"\nCONFIG_SECURITY_LOADPIN=y\n")
        self.assertIn("CONFIG_SECURITY_LOADPIN", result["baseline_regressions"])
        self.assertFalse(result["offline_prerequisites_met"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
