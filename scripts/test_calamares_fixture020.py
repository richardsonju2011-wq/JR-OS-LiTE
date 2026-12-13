"""Validate real fixture construction; not native installer runtime evidence."""
import ast,json,subprocess,sys,tempfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class FixtureTests(unittest.TestCase):
    def test_disposable_disk_is_opt_in_and_must_remain_byte_identical(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture=Path(directory)/'fixture';reports=Path(directory)/'reports'
            subprocess.run([sys.executable,'-B',str(ROOT/'release/prepare-calamares-ui-fixture.py'),
                str(ROOT),str(fixture),str(reports),'--disk-preflight'],check=True)
            script=(fixture/'debian/test-qemu.sh').read_text()
            self.assertIn('truncate -s 16G "$work/installer-target.img"',script)
            self.assertIn('-device virtio-blk-pci,drive=jr-install-target,serial=JR-TEST-DISPOSABLE',script)
            self.assertNotIn('format=raw,if=virtio',script)
            self.assertIn('serial=JR-LIVE-SOURCE',script)
            self.assertIn('root=UUID=$fixture_root_uuid',script)
            self.assertNotIn('guest_timeout=2700',script)
            self.assertIn('guest_timeout=1500',script)
            self.assertIn('sha256sum -c "$work/installer-target-SHA256SUMS"',script)
            self.assertIn('JR_CALAMARES_DISK_CAPACITY_AND_PARTITION_PAGE_PASSED',script)
            self.assertTrue(json.loads((reports/'fixture-scope.json').read_text())['disposable_disk_preflight'])
            self.assertFalse(json.loads((reports/'fixture-scope.json').read_text())['disk_install_qualified'])
    def test_distinct_native_scope_and_original_product_preserved(self):
        original=(ROOT/'debian/test-qemu.sh').read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            fixture=Path(directory)/'fixture';reports=Path(directory)/'reports'
            subprocess.run([sys.executable,'-B',str(ROOT/'release/prepare-calamares-ui-fixture.py'),
                str(ROOT),str(fixture),str(reports)],check=True)
            controller=(fixture/'debian/qemu-app-center.py').read_text()
            ast.parse(controller)
            script=(fixture/'debian/test-qemu.sh').read_text()
            self.assertNotIn('JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED',script)
            self.assertIn('JR_CALAMARES_NATIVE_AUTH_CANCEL_PASSED',script)
            self.assertIn('dbus-x11 e2fsprogs dosfstools cracklib-runtime wamerican calamares calamares-settings-debian',script)
            self.assertIn('/product/release/check-filesystem-tools020.py',script)
            self.assertIn('chroot "$root" update-cracklib',script)
            self.assertIn('/product/release/check-password-dictionary020.py',script)
            self.assertIn('Missing standard D-Bus X11 helper',controller)
            self.assertIn("'/usr/bin/pkexec','/usr/bin/calamares'",controller)
            self.assertIn('JR_NATIVE_TRY_RETURNS_TO_DESKTOP',controller)
            self.assertIn("'actual Calamares accessibility tree'",controller)
            self.assertIn('Try unexpectedly started an installer',controller)
            self.assertIn("call('wmctrl','-i','-c',chooser)",controller)
            self.assertIn('natural chooser process exit',controller)
            self.assertNotIn("'windowclose'",controller)
            self.assertIn("'--enable-accessibility'",controller)
            self.assertIn('/etc/xdg/Xwayland-session.d/00-at-spi',controller)
            self.assertIn('Native X11 accessibility bus advertisement differs',controller)
            self.assertNotIn('xhost',controller.replace('xhost permission changes',''))
            self.assertNotIn('QT_LINUX_ACCESSIBILITY_ALWAYS_ON',controller)
            self.assertIn('Installer bypassed negative/positive native authentication',controller)
            self.assertFalse(json.loads((reports/'fixture-scope.json').read_text())['disk_install_qualified'])
            self.assertNotIn('-drive "file=$work/installer-target.img',script)
            self.assertEqual(original,(ROOT/'debian/test-qemu.sh').read_bytes())
if __name__=='__main__':unittest.main()
