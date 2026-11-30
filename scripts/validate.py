#!/usr/bin/env python3
"""Validate the target configuration and exercise the host build wrapper."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BuildTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.checkout = Path(workspace.name) / "checkout with spaces"
        self.cros = self.checkout / "chromite/bin/cros"
        self.log = self.checkout / "calls"
        self.plan = [
            "build-packages --board=skywalker --chromium",
            "build-image --board=skywalker base",
        ]

    def run_build(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts/build.py"), "--checkout",
             str(self.checkout), *args],
            capture_output=True, text=True,
        )

    def fake_checkout(self, tool_body):
        self.cros.parent.mkdir(parents=True)
        (self.checkout / ".repo").mkdir()
        (self.checkout / "src/overlays/overlay-skywalker").mkdir(parents=True)
        self.cros.write_text(
            '#!/bin/sh\nprintf "%s\\n" "$*" >> calls\n' + tool_body,
            encoding="utf-8",
        )
        self.cros.chmod(0o755)

    def test_target_and_policy(self):
        config = json.loads((ROOT / "config/skywalker.json").read_text(encoding="utf-8"))
        target = config["target"]
        self.assertEqual(config["build"], "001")
        self.assertEqual((target["board"], target["variant"], target["requested_revision"]),
                         ("skywalker", "obiwan", 3))
        self.assertEqual((target["soc"], target["arch"], target["upstream_kernel_series"]),
                         ("MT8189", "aarch64", "6.6"))
        self.assertIs(target["hardware_verified"], False)
        self.assertEqual(config["build_profile"], {
            "image": "base", "browser": "chromium",
            "rootfs_verification": True, "branding_in_image": False,
        })
        self.assertEqual(config["runtime_policy"], {
            "android": "disabled", "graphics": "upstream-default",
            "thermal": "upstream-default", "power": "upstream-default",
            "hardware_security": "upstream-default", "internal_storage_writes": False,
        })

    def test_dry_run_does_not_call_tools(self):
        self.fake_checkout("exit 99\n")
        result = self.run_build()
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in self.plan:
            self.assertIn(command, result.stdout)
        self.assertFalse(self.log.exists())

    def test_execute_requires_checkout(self):
        result = self.run_build("--execute")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected a synced ChromiumOS checkout", result.stderr)

    def test_execute_requires_tool(self):
        self.fake_checkout("exit 99\n")
        self.cros.chmod(0o644)
        result = self.run_build("--execute")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected an executable", result.stderr)
        self.assertFalse(self.log.exists())

    def test_execute_calls_tools_in_order(self):
        self.fake_checkout("exit 0\n")
        result = self.run_build("--execute")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text(encoding="utf-8").splitlines(), self.plan)

    def test_execute_stops_after_failure(self):
        self.fake_checkout("exit 42\n")
        result = self.run_build("--execute")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Upstream command failed (42)", result.stderr)
        self.assertEqual(self.log.read_text(encoding="utf-8").splitlines(), self.plan[:1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
