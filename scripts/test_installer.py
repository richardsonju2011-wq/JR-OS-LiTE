#!/usr/bin/env python3
"""Test installer output and cancellation using disposable raw image files."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from installer import InstallCancelled, TransferMeter, install_image, local_absolute_path
from test_inspect_image import raw_image


class InstallerTests(unittest.TestCase):
    def test_measured_transfer_speed_eta_and_phase_reset(self):
        times = iter((10, 12, 14))
        meter = TransferMeter(clock=lambda: next(times))
        self.assertIn("estimating", meter.describe("copy", 0, 4 * 1048576))
        status = meter.describe("copy", 2 * 1048576, 4 * 1048576)
        self.assertIn("1.0 MiB/s", status)
        self.assertIn("2 s remaining", status)
        self.assertIn("estimating", meter.describe("verify", 0, 4 * 1048576))

    def test_io_failure_cleans_staging_and_allows_retry(self):
        with patch("installer.os.fsync", side_effect=OSError("simulated I/O failure")):
            with self.assertRaises(OSError):
                install_image(self.source, self.destination, self.checksum)
        self.assert_no_output()
        install_image(self.source, self.destination, self.checksum)
        self.assertEqual(self.destination.read_bytes(), self.data)

    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.directory = Path(workspace.name).resolve()
        self.source = self.directory / "source image.bin"
        self.destination = self.directory / "installed image.img"
        self.data = raw_image()
        self.source.write_bytes(self.data)
        self.checksum = hashlib.sha256(self.data).hexdigest()

    def assert_no_output(self):
        self.assertFalse(self.destination.exists())
        self.assertEqual(list(self.directory.glob(".jr-install-*")), [])

    def test_headless_installer_creates_exact_image_and_reports_digest(self):
        result = subprocess.run(
            [sys.executable, "-B", str(Path(__file__).with_name("installer.py")),
             "--headless", "--source", str(self.source), "--destination", str(self.destination),
             "--sha256", self.checksum.upper()],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["destination"], str(self.destination))
        self.assertEqual(report["sha256"], self.checksum)
        self.assertEqual(report["inspection"], "gpt-layout-and-sha256")
        self.assertEqual(self.destination.read_bytes(), self.data)
        self.assertEqual(self.source.read_bytes(), self.data)
        self.assertEqual(list(self.directory.glob(".jr-install-*")), [])

    def test_bad_checksum_leaves_no_file(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            install_image(self.source, self.destination, "0" * 64)
        self.assert_no_output()

    def test_bad_gpt_leaves_no_file_even_with_matching_checksum(self):
        self.data[512 + 16] ^= 1
        self.source.write_bytes(self.data)
        with self.assertRaisesRegex(ValueError, "invalid primary GPT header CRC"):
            install_image(self.source, self.destination, hashlib.sha256(self.data).hexdigest())
        self.assert_no_output()

    def test_existing_destination_is_untouched(self):
        self.destination.write_bytes(b"previous image")
        with self.assertRaises(FileExistsError):
            install_image(self.source, self.destination, self.checksum)
        self.assertEqual(self.destination.read_bytes(), b"previous image")

    def test_session_installer_requires_designated_output_folder(self):
        output = self.directory / "tmpfs-fixture"
        output.mkdir()
        with self.assertRaisesRegex(ValueError, "directly in"):
            install_image(self.source, self.destination, self.checksum, output_root=output)
        self.assert_no_output()
        target = output / "copy.bin"
        install_image(self.source, target, self.checksum, output_root=output)
        self.assertEqual(target.read_bytes(), self.data)

    def test_destination_created_concurrently_is_untouched(self):
        def create_destination(phase, *_counts):
            if phase == "Publishing image":
                self.destination.write_bytes(b"another program's file")

        with self.assertRaises(FileExistsError):
            install_image(self.source, self.destination, self.checksum,
                          progress=create_destination)
        self.assertEqual(self.destination.read_bytes(), b"another program's file")
        self.assertEqual(list(self.directory.glob(".jr-install-*")), [])

    def test_cancel_during_copying_and_verification(self):
        for target in ("Copying image", "Checking GPT and SHA-256"):
            with self.subTest(phase=target):
                stopped = False

                def cancel_when_progress_arrives(phase, _done, _total):
                    nonlocal stopped
                    if phase == target:
                        stopped = True

                with self.assertRaises(InstallCancelled):
                    install_image(self.source, self.destination, self.checksum,
                                  progress=cancel_when_progress_arrives,
                                  cancelled=lambda: stopped)
                self.assert_no_output()

    def test_folder_is_not_accepted_as_source(self):
        directory = self.directory / "folder.bin"
        directory.mkdir()
        with self.assertRaisesRegex(ValueError, "regular source image file"):
            install_image(directory, self.destination, self.checksum)
        self.assert_no_output()

    def test_not_enough_free_space_stops_before_copy(self):
        usage = shutil.disk_usage(self.directory)
        with patch("installer.shutil.disk_usage", return_value=usage._replace(free=0)):
            with self.assertRaisesRegex(OSError, "bytes of free space"):
                install_image(self.source, self.destination, self.checksum)
        self.assert_no_output()

    def test_source_mutation_after_preflight_is_rejected(self):
        def extend_source(phase, done, _total):
            if phase == "Copying image" and done == 0:
                with self.source.open("ab") as stream:
                    stream.write(b"another program changed this file")

        with self.assertRaisesRegex(ValueError, "source image changed"):
            install_image(self.source, self.destination, self.checksum, progress=extend_source)
        self.assert_no_output()

    def test_link_is_not_accepted_as_source_or_destination_parent(self):
        link = self.directory / "source link.bin"
        real_target = self.directory / "real target"
        real_target.mkdir()
        folder_link = self.directory / "folder link"
        try:
            link.symlink_to(self.source)
            folder_link.symlink_to(real_target, target_is_directory=True)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"creating symbolic links is unavailable: {exc}")
        with self.assertRaisesRegex(ValueError, "regular source image file"):
            install_image(link, self.destination, self.checksum)
        with self.assertRaisesRegex(ValueError, "without symbolic links or junctions"):
            install_image(self.source, folder_link / "new.img", self.checksum)
        self.assertEqual(list(real_target.iterdir()), [])
        self.assert_no_output()

    @unittest.skipUnless(os.name == "nt", "Windows device and reserved path syntax")
    def test_windows_device_names_are_rejected_without_opening(self):
        for name in (r"\\.\PhysicalDrive0", r"\\?\GLOBALROOT\Device\Harddisk0",
                     r"\\example\share\system.img", r"C:\NUL.img", r"C:\real.img:stream"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                local_absolute_path(Path(name))


if __name__ == "__main__":
    unittest.main(verbosity=2)
