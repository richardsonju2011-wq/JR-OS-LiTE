"""Real fixture generation and preservation contracts, not installation passes."""
import ast
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import importlib.util
import io
import os
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]


class FullFixtureTests(unittest.TestCase):
    def test_busy_native_ui_retry_is_read_only_bounded_and_never_a_pass(self):
        spec=importlib.util.spec_from_file_location('full_install',ROOT/'release/calamares-full-install020.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        page=Mock(side_effect=subprocess.TimeoutExpired(['read-only-observer'],40))
        self.assertIsNone(module.installation_page(page,lambda:True))
        with self.assertRaisesRegex(RuntimeError,'exited'):module.installation_page(page,lambda:False)
        expected=[{'name':'Done','role':'button','enabled':True}]
        self.assertEqual(module.installation_page(lambda:expected,lambda:True),expected)
        with self.assertRaisesRegex(ValueError,'native failure'):
            module.installation_page(Mock(side_effect=ValueError('native failure')),lambda:True)
        probe=(ROOT/'debian/qemu-accessible-widgets.py').read_text()
        self.assertIn('(store_only or installer_only) and not diagnostic',probe)
        source=(ROOT/'release/calamares-full-install020.py').read_text()
        self.assertIn("wait(finished, 'actual native disk installation completion', seconds=900)",source)
    def test_firmware_mode_is_explicit_and_invalid_modes_make_no_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory);env=dict(os.environ,JR_INSTALL_FIRMWARE='uefi')
            subprocess.run([sys.executable,'-B',str(ROOT/'release/prepare-full-install020.py'),
                str(ROOT),str(base/'fixture'),str(base/'reports')],check=True,env=env)
            scope=json.loads((base/'reports/fixture-scope.json').read_text())
            self.assertEqual(scope['virtual_firmware'],'uefi')
            self.assertFalse(scope['secure_boot_qualified'])
            script=(base/'fixture/debian/test-qemu.sh').read_text()
            self.assertIn('"${install_firmware_args[@]}"',script)
            self.assertIn('readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd',script)
            self.assertIn('jr-test-install-firmware',script)
            env['JR_INSTALL_FIRMWARE']='obiwan'
            result=subprocess.run([sys.executable,'-B',str(ROOT/'release/prepare-full-install020.py'),
                str(ROOT),str(base/'invalid'),str(base/'invalid-reports')],env=env,capture_output=True)
            self.assertNotEqual(result.returncode,0)
            self.assertFalse((base/'invalid').exists())

    def test_native_reply_capture_is_bounded_and_drains_excess(self):
        spec = importlib.util.spec_from_file_location('capture', ROOT / 'release/capture-kpm020.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        source = io.BytesIO(b'x' * 100000)
        target = io.BytesIO()
        module.drain(source, target)
        self.assertEqual(target.getvalue(), b'x' * 65536)
        self.assertEqual(source.tell(), 100000)

    def test_actual_native_confirmation_label_is_matched_without_case_folding(self):
        # Actual 7976bcd/49023135966 PNG 160: Qt's final dialog exports
        # "Install Now", distinct from the main-page "Install" button.
        tree = ast.parse((ROOT / 'release/calamares-full-install020.py').read_text())
        install = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'install')
        button = next(node for node in install.body if isinstance(node, ast.FunctionDef) and node.name == 'button')
        confirmation = next(node for node in install.body if isinstance(node, ast.Assign)
                            and any(isinstance(target, ast.Name) and target.id == 'confirmation' for target in node.targets))
        controls = [{'name': 'Install Now', 'role': 'button', 'enabled': True},
                    {'name': 'Install', 'role': 'button', 'enabled': True},
                    {'name': 'Go Back', 'role': 'button', 'enabled': True}]
        def wait(probe, label):
            result = probe()
            if not result:
                raise RuntimeError('Timed out: ' + label)
            return result
        namespace = {'page': lambda: controls, 'wait': wait}
        exec(compile(ast.Module(body=[button], type_ignores=[]), '<actual native button probe>', 'exec'), namespace)
        chosen = namespace['button'](ast.literal_eval(confirmation.value.args[0]))
        self.assertIs(chosen, controls[0])
        with self.assertRaises(RuntimeError):
            namespace['button']('Install now')
        controls[0]['enabled'] = False
        with self.assertRaises(RuntimeError):
            namespace['button']('Install Now')

    def test_actual_install_mode_preserves_original_and_requires_real_disk_boot(self):
        original = (ROOT / 'debian/test-qemu.sh').read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / 'fixture'
            reports = Path(directory) / 'reports'
            subprocess.run([sys.executable, '-B', str(ROOT / 'release/prepare-full-install020.py'),
                            str(ROOT), str(fixture), str(reports)], check=True)
            driver = (fixture / 'debian/qemu-app-center.py').read_text()
            ast.parse(driver)
            probe = (fixture / 'debian/qemu-accessible-widgets.py').read_text()
            ast.parse(probe)
            self.assertIn("installer_error=sys.argv[1:]==['--installer-error']", probe)
            self.assertIn("not widgets[-1]['password'] and not widgets[-1]['editable']", probe)
            self.assertIn('min(iface.get_character_count(),16384)', probe)
            script = (fixture / 'debian/test-qemu.sh').read_text()
            self.assertIn('JR_NATIVE_FULL_DISK_INSTALL_SOURCE_PHASE_PASSED', script)
            self.assertIn('fdisk ovmf dosfstools',script)
            self.assertLess(script.index('test -x /usr/sbin/fsck.fat'),script.index('work=$(mktemp -d)'))
            self.assertIn('secrets.token_urlsafe(24)', script)
            self.assertNotIn('secrets.token_hex(16)', script)
            actual=(ROOT/'release/calamares-full-install020.py').read_text()
            self.assertIn('check(password.encode()', actual)
            self.assertIn("shutil.copy2('/usr/bin/xdotool'",actual)
            self.assertIn("stat().st_mode & 0o111",actual)
            self.assertIn("'ldd','/usr/bin/xdotool'",actual)

            self.assertLess(actual.index('check(password.encode()'),actual.index('def enter('))
            self.assertIn("'--delay', '80'", actual)

            self.assertIn('root=UUID=$fixture_root_uuid', script)
            self.assertIn('-cdrom /installer-iso/JR-OS-LiTE-x86_64.iso', script)
            self.assertIn('9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996', script)
            self.assertNotIn('sha256sum -c "$work/installer-target-SHA256SUMS"', script)
            self.assertIn('blank-target-SHA256SUMS', script)
            self.assertIn('test-installed-disk020.sh', script)
            self.assertIn('prepare-squashfs-source020.py', script)
            self.assertIn('installed-auth020.py', script)
            boot_auth=(ROOT/'release/test-installed-disk020.sh').read_text()
            self.assertIn('name=opt/jr-test-password,file=$work/root/root/jr-ci-password',boot_auth)
            self.assertIn('grep -Fx JR_ACTUAL_INSTALLED_PASSWORD_LOGIN_PASSED',boot_auth)
            self.assertIn('for capture in installer-copied installer-restarted',boot_auth)
            self.assertIn('readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd',boot_auth)
            self.assertIn("table['label']=='gpt'",boot_auth)
            self.assertIn("'/usr/sbin/fsck.fat','-n'",boot_auth)
            self.assertIn("'virtual_firmware':firmware",actual)

            self.assertIn("first['boot_id']!=second['boot_id']",boot_auth)
            self.assertIn("second['previous_mode']==second['selected_mode']=='lite'",boot_auth)
            self.assertIn("second['sentinel_preexisted'] is True",boot_auth)

            auth=(ROOT/'release/installed-auth020.py').read_text()
            ast.parse(auth)
            self.assertIn('pam_unix(gdm-password:auth): authentication failure',auth)
            self.assertIn("assert widget('password')",auth)
            self.assertIn("'JR OS Lite Desktop'",auth)
            self.assertIn('JR_ACTUAL_INSTALLED_PASSWORD_LOGIN_PASSED',auth)
            self.assertIn('stat.S_IMODE(info.st_mode)&0o077',auth)
            self.assertNotIn('chpasswd',auth)
            self.assertNotIn('AutomaticLoginEnable',auth)

            self.assertIn('squashfs-tools kmod', script)
            preflight = (ROOT / 'release/prepare-squashfs-source020.py').read_text()
            ast.parse(preflight)
            self.assertIn("subprocess.run(['/usr/sbin/modprobe', name], check=True", preflight)
            self.assertIn("'loop,ro,nodev,nosuid,noexec'", preflight)
            self.assertIn("Path('/proc/filesystems').read_text().split()", preflight)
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
