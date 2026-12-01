"""Exercise actual compiled device trees and isolation rules on Linux."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from isolate_dtb import get, isolate


@unittest.skipUnless(shutil.which("dtc") and shutil.which("fdtput"), "device tree tools")
class IsolationTests(unittest.TestCase):
    def test_disables_ufs_mmc_and_pci_while_preserving_usb_and_thermal(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "source.dts"
            blob = folder / "source.dtb"
            result = folder / "isolated.dtb"
            source.write_text('''/dts-v1/;
                / {
                    compatible = "google,obiwan", "mediatek,mt8189";
                    ufs { compatible = "mediatek,mt8189-ufshci"; status = "okay"; };
                    mmc { compatible = "mediatek,mt8189-mmc"; };
                    pcie { compatible = "mediatek,mt8189-pcie"; status = "okay"; };
                    usb { compatible = "mediatek,mt8189-xhci"; status = "okay"; };
                    thermal-zones { status = "okay"; };
                    ufs_pins { status = "okay"; };
                    ufscfg { compatible = "mediatek,mt8189-ufscfg-ao"; status = "okay"; };
                };
            ''', encoding="ascii")
            subprocess.run(["dtc", "-I", "dts", "-O", "dtb", "-o", str(blob),
                            str(source)], check=True)
            before = blob.read_bytes()
            report = isolate(blob, result)
            self.assertEqual(len(report["disabled_controllers"]), 3)
            for path in ("/ufs", "/mmc", "/pcie"):
                self.assertEqual(get(result, path, "status"), "disabled")
            for path in ("/usb", "/thermal-zones", "/ufs_pins", "/ufscfg"):
                self.assertEqual(get(result, path, "status"), "okay")
            self.assertEqual(before, blob.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
