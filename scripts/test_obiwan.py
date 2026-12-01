"""Test source overlay selection against the supplied target observation."""
import json
import unittest
from resolve_obiwan import ROOT, resolve


class ObiwanTests(unittest.TestCase):
    def setUp(self):
        self.target = json.loads((ROOT / "hardware/build008-target.json").read_text())
        self.rules = json.loads((ROOT / "hardware/obiwan-overlay-rules.json").read_text())

    def test_supplied_target(self):
        result = resolve(self.target, self.rules)
        self.assertEqual(result["selected_overlays"], [
            "mt8189-skywalker-obiwan-kb.dtbo",
            "mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo"])
        self.assertEqual(result["bits_outside_obiwan_overlay_masks"], "0x40000000")
        self.assertIn("blocked", result["external_boot"])

    def test_other_population_changes_selection(self):
        self.target["fw_config"] = 0x0280000B
        names = resolve(self.target, self.rules)["selected_overlays"]
        self.assertEqual(len(names), 4)
        self.assertIn("mt8189-skywalker-obiwan-kb-backlight.dtbo", names)
        self.assertIn("mt8189-skywalker-obiwan-rt5682i-rt1019p.dtbo", names)

    def test_reject_unknown_family_and_invalid_fields(self):
        for key, value in (("sku", -1), ("fw_config", True),
                           ("compatible", ["google,other"])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                resolve({**self.target, key: value}, self.rules)


if __name__ == "__main__":
    unittest.main(verbosity=2)
