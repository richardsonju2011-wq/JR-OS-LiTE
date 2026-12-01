#!/usr/bin/env python3
"""Validate the target configuration and exercise the host build wrapper."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import build

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = {
    "logical_cpus": 4,
    "ram_bytes": 64_000_000_000,
    "available_ram_bytes": 20_000_000_000,
    "free_checkout_bytes": 300_000_000_000,
}
PIN = "87429e3b36a337391ad4bd02c58535f3393bf1d3"
MANIFEST = f'<manifest><project name="test" path="chromite" revision="{PIN}"/></manifest>'
RUN_ID = "test-run"


class BuildTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.checkout = Path(workspace.name) / "checkout with spaces"
        self.cros = self.checkout / "chromite/bin/cros"
        self.evidence = self.checkout / "src/build/jr-os-lite" / RUN_ID
        self.config = build.read_config()

    def fake_checkout(self):
        self.cros.parent.mkdir(parents=True)
        self.cros.touch()
        (self.checkout / ".repo").mkdir()
        (self.checkout / "src/overlays/overlay-skywalker").mkdir(parents=True)

    def test_target_and_policy(self):
        target = self.config["target"]
        self.assertEqual(self.config["build"], "004")
        self.assertEqual((target["board"], target["variant"], target["requested_revision"]),
                         ("skywalker", "obiwan", 3))
        self.assertEqual((target["soc"], target["arch"], target["upstream_kernel_series"]),
                         ("MT8189", "aarch64", "6.6"))
        self.assertIs(target["hardware_verified"], False)
        self.assertEqual(self.config["upstream"]["revision"], PIN)
        self.assertEqual(self.config["build_profile"], {
            "image": "base", "browser": "chromium",
            "rootfs_verification": True, "branding_in_image": False,
        })
        self.assertEqual(self.config["runtime_policy"], {
            "android": "disabled", "graphics": "upstream-default",
            "thermal": "upstream-default", "power": "upstream-default",
            "hardware_security": "upstream-default", "internal_storage_writes": False,
        })

    def test_dry_run_does_not_call_tools(self):
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/build.py"), "--checkout",
             str(self.checkout), "--jobs", "2"], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(PIN, result.stdout)
        self.assertIn("build-packages --board=skywalker --chromium --jobs=2", result.stdout)
        self.assertIn("build-image --board=skywalker --jobs=2 base", result.stdout)
        self.assertIn("--output-root=/mnt/host/source/src/build/jr-os-lite/RUN_ID/images",
                      result.stdout)
        self.assertFalse(self.checkout.exists())

    def test_execute_requires_linux(self):
        with patch("build.platform.system", return_value="Windows"):
            with self.assertRaisesRegex(ValueError, "requires an x86_64 Linux"):
                build.run_build(self.checkout, self.config, 1, RUN_ID)

    def test_probe_and_package_stages_do_not_plan_an_image(self):
        for stage, flags in (("dependencies", ["--pretend"]),
                             ("prebuilts", ["--pretend", "--usepkgonly"]),
                             ("jr-package", ["chromeos-base/jr-os-lite"])):
            with self.subTest(stage=stage):
                commands = build.build_commands(self.checkout, self.config, 1, RUN_ID, stage)
                self.assertEqual(len(commands), 1)
                self.assertEqual(commands[0][1], "build-packages")
                self.assertEqual(commands[0][-len(flags):], flags)

    def test_execute_requires_checkout(self):
        with self.assertRaisesRegex(ValueError, "expected a synced ChromiumOS checkout"):
            build.verify_checkout(self.checkout, self.config)

    def test_execute_requires_tool(self):
        self.fake_checkout()
        with patch("build.os.access", return_value=False):
            with self.assertRaisesRegex(ValueError, "expected an executable"):
                build.verify_checkout(self.checkout, self.config)

    def test_execute_requires_resources(self):
        with self.assertRaisesRegex(ValueError, "preflight limit is 4"):
            build.check_capacity(RESOURCES, 5)
        with self.assertRaisesRegex(ValueError, "at least 200 GB"):
            build.check_capacity(dict(RESOURCES, free_checkout_bytes=0), 1)

    def test_execute_requires_exact_manifest_and_checks_for_changes(self):
        self.fake_checkout()
        pinned = MANIFEST.replace("</manifest>", (
            f'<project name="optional" revision="{PIN}" groups="notdefault,test"/>'
            "</manifest>"
        ))
        with patch("build.os.access", return_value=True):
            with patch("build.capture", side_effect=[PIN.encode(), pinned.encode(),
                                                    MANIFEST.encode(), b""]) as capture:
                self.assertEqual(build.verify_checkout(self.checkout, self.config),
                                 MANIFEST.encode())
                self.assertEqual(capture.call_args.args[0][:3], ["repo", "forall", "-e"])

            missing = f'<manifest><project name="wrong" revision="{PIN}"/></manifest>'
            with patch("build.capture", side_effect=[PIN.encode(), pinned.encode(),
                                                    missing.encode()]):
                with self.assertRaisesRegex(ValueError, "resolved projects differ"):
                    build.verify_checkout(self.checkout, self.config)

    @patch("build.inspect_image", return_value={"sha256": "0" * 64})
    @patch("build.subprocess.run")
    @patch("build.verify_checkout", return_value=MANIFEST.encode())
    @patch("build.host_resources", return_value=RESOURCES)
    def test_execute_calls_tools_in_order(self, _host, _manifest, run, inspect):
        def create_image(command, **kwargs):
            if command[1] == "build-image":
                image = self.evidence / "images/skywalker/latest/chromiumos_base_image.bin"
                image.parent.mkdir(parents=True)
                image.touch()

        run.side_effect = create_image
        build.run_build(self.checkout, self.config, 2, RUN_ID)
        self.assertEqual([call.args[0][1] for call in run.call_args_list],
                         ["build-packages", "build-image"])
        self.assertIn("--jobs=2", run.call_args_list[0].args[0])
        inspect.assert_called_once()
        self.assertTrue((self.evidence / "packages.log").is_file())
        self.assertTrue((self.evidence / "image.log").is_file())
        self.assertTrue((self.evidence / "image.json").is_file())
        self.assertEqual((self.evidence / "SHA256SUMS").read_text(encoding="ascii"),
                         f"{'0' * 64}  images/skywalker/latest/chromiumos_base_image.bin\n")
        self.assertEqual((self.evidence / "manifest.xml").read_text(encoding="utf-8"),
                         MANIFEST)

    @patch("build.subprocess.run", side_effect=subprocess.CalledProcessError(42, ["cros"]))
    @patch("build.verify_checkout", return_value=MANIFEST.encode())
    @patch("build.host_resources", return_value=RESOURCES)
    def test_execute_stops_after_failure(self, _host, _manifest, run):
        with self.assertRaises(subprocess.CalledProcessError) as error:
            build.run_build(self.checkout, self.config, 1, RUN_ID)
        self.assertEqual(error.exception.returncode, 42)
        run.assert_called_once()
        self.assertTrue((self.evidence / "packages.log").is_file())
        self.assertFalse((self.evidence / "image.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
