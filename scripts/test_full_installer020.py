"""Real fixture generation and preservation contracts, not installation passes."""
import ast
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FullFixtureTests(unittest.TestCase):
    def test_actual_install_mode_preserves_original_and_requires_real_disk_boot(self):
        original = (ROOT / 'debian/test-qemu.sh').read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / 'fixture'
            reports = Path(directory) / 'reports'
            subprocess.run([sys.executable, '-B', str(ROOT / 'release/prepare-full-install020.py'),
                            str(ROOT), str(fixture), str(reports)], check=True)
            driver = (fixture / 'debian/qemu-app-center.py').read_text()
            ast.parse(driver)
            script = (fixture / 'debian/test-qemu.sh').read_text()
            self.assertIn('JR_NATIVE_FULL_DISK_INSTALL_SOURCE_PHASE_PASSED', script)
            self.assertIn('root=UUID=$fixture_root_uuid', script)
            self.assertIn('-cdrom /installer-iso/JR-OS-LiTE-x86_64.iso', script)
            self.assertIn('e8b2c7ad75ad1b6aa269e4f933984e029b4df149cca4a9d68ac7c81d8dc5e1c7', script)
            self.assertNotIn('sha256sum -c "$work/installer-target-SHA256SUMS"', script)
            self.assertIn('blank-target-SHA256SUMS', script)
            self.assertIn('test-installed-disk020.sh', script)
            self.assertIn('Installer bypassed negative/positive native authentication', driver)
            self.assertIn('ordinary chooser window close', driver)
            self.assertIn('actual_install_attempt', (reports / 'fixture-scope.json').read_text())
            scope = json.loads((reports / 'fixture-scope.json').read_text())
            self.assertFalse(scope['disk_install_qualified'])
            self.assertFalse(scope['publish_binary'])
            boot = '\n'.join(line for line in (ROOT / 'release/test-installed-disk020.sh').read_text().splitlines()
                             if not line.startswith('#'))
            self.assertNotIn('-kernel', boot)
            self.assertNotIn('-cdrom', boot)
            self.assertIn('e2fsck -fn', boot)
            self.assertEqual(original, (ROOT / 'debian/test-qemu.sh').read_bytes())


if __name__ == '__main__':
    unittest.main()
