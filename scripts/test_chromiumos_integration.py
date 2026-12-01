"""Test the generated Skywalker overlay and its cleanup."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from chromiumos_integration import BSP, BSP_JR, BSP_PIN, COMPONENTS, stage_integration


class OverlayTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.checkout = Path(temporary.name)
        self.overlay = self.checkout / "src/overlays/overlay-skywalker"
        self.bsp = self.overlay / "chromeos-base" / BSP
        self.bsp.mkdir(parents=True)
        self.original = b'RDEPEND="\n\tchromeos-base/chromeos-bsp-baseboard-skywalker\n"\n'
        (self.bsp / BSP_PIN).write_bytes(self.original)
        self.profile = self.overlay / "profiles/base"
        self.profile.mkdir(parents=True)
        self.evidence = self.checkout / ".repo"
        self.evidence.mkdir()

    def test_stage_complete_package_and_record_digests(self):
        with stage_integration(self.checkout, self.evidence):
            report = json.loads((self.evidence / "jr-overlay-sha256.json").read_text())
            for name in COMPONENTS:
                path = f"chromeos-base/jr-os-lite/files/{name}"
                self.assertEqual(report[path], hashlib.sha256(
                    (self.overlay / path).read_bytes()).hexdigest())
            self.assertIn(b"chromeos-base/jr-os-lite", (self.bsp / BSP_JR).read_bytes())
            self.assertIn("python:3.11 tk", (self.profile / "package.use").read_text())
        self.assertFalse((self.bsp / BSP_JR).exists())
        self.assertFalse((self.profile / "package.use").exists())
        self.assertFalse((self.overlay / "chromeos-base/jr-os-lite").exists())

    def test_preserve_profile_and_recover_from_build_failure(self):
        package_use = self.profile / "package.use"
        package_use.write_bytes(b"example/tool flag\n")
        with self.assertRaisesRegex(RuntimeError, "tool failed"):
            with stage_integration(self.checkout, self.evidence):
                raise RuntimeError("tool failed")
        self.assertEqual(package_use.read_bytes(), b"example/tool flag\n")
        self.assertEqual((self.bsp / BSP_PIN).read_bytes(), self.original)
        self.assertFalse((self.evidence / "jr-os-lite-integration").exists())

    def test_package_is_not_overwritten(self):
        directory = self.overlay / "chromeos-base/jr-os-lite"
        directory.mkdir()
        marker = directory / "keep"
        marker.touch()
        with self.assertRaises(FileExistsError):
            with stage_integration(self.checkout, self.evidence):
                self.fail("unexpected stage")
        self.assertTrue(marker.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
