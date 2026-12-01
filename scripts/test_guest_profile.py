"""Test AOSP artifact validation using small disposable regular files."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from desktop import read_profile
from guest_profile import make_profile


class GuestProfileTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.manifest = {
            "aosp_build": "aosp-ci-test",
            "kernel": self.asset("Image", bytes(56) + b"ARM\x64" + bytes(4)),
            "initrd": self.asset("ramdisk", b"fixture initrd"),
            "disks": [self.asset("system.raw", bytes(512))],
            "kernel_params": "bootconfig console=hvc0",
        }

    def asset(self, name, contents):
        (self.directory / name).write_bytes(contents)
        return {"path": name, "sha256": hashlib.sha256(contents).hexdigest()}

    def test_verified_profile_can_be_loaded_by_the_desktop(self):
        result = make_profile(self.directory, self.manifest)
        profile = self.directory / "android.json"
        profile.write_text(json.dumps(result), encoding="utf-8")
        launch = read_profile(profile)
        self.assertIn(f"--kernel={self.directory / 'Image'}", launch.start_args)
        self.assertIn("--kernel-params=bootconfig console=hvc0", launch.start_args)
        self.assertIn("--memory-mib=1024", launch.start_args)

    def test_declines_changed_input(self):
        (self.directory / "ramdisk").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            make_profile(self.directory, self.manifest)

    def test_declines_wrong_architecture_and_sparse_disk(self):
        original_kernel = self.manifest["kernel"]
        self.manifest["kernel"] = self.asset("wrong", bytes(64))
        with self.assertRaisesRegex(ValueError, "ARM64"):
            make_profile(self.directory, self.manifest)
        self.manifest["kernel"] = original_kernel
        self.manifest["disks"] = [self.asset("sparse", b"\x3a\xff\x26\xed" + bytes(508))]
        with self.assertRaisesRegex(ValueError, "raw files"):
            make_profile(self.directory, self.manifest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
