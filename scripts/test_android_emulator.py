"""Controller/profile safety tests; synthetic fixtures do not prove Android boot."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import android_emulator as runtime
import desktop


class EmulatorTests(unittest.TestCase):
    def test_status_does_not_create_or_spawn(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'absent'
            with patch('subprocess.Popen', side_effect=AssertionError('spawned')):
                self.assertEqual(runtime.control(root, 'status')['state'], 'stopped')
            self.assertFalse(root.exists())

    def test_resource_and_argument_guards(self):
        for avd, memory, cpus in (('bad;command', 2048, 2), ('jr', 9000, 2), ('jr', True, 1), ('jr', 2048, 8)):
            with self.subTest(avd=avd, memory=memory, cpus=cpus), self.assertRaises(ValueError):
                runtime.command('emulator', avd, memory, cpus, True, 'auto')
        cmd = runtime.command('emulator', 'jr', 2560, 2, True, 'off')
        self.assertIn('-no-snapshot', cmd)
        self.assertNotIn('-selinux', cmd)
        self.assertNotIn('-writable-system', cmd)
        self.assertNotIn('-no-sandbox', cmd)

    def test_compact_rendering_keeps_security_arguments(self):
        normal = runtime.command('emulator', 'jr', 2560, 2, True, 'auto')
        compact = runtime.command('emulator', 'jr', 2560, 2, True, 'auto', True)
        self.assertEqual(compact[:len(normal)], normal)
        self.assertEqual(compact[len(normal):], ['-skin', '480x800', '-dpi-device', '160', '-feature', '-Vulkan'])
        with self.assertRaises(ValueError):
            runtime.command('emulator', 'jr', 2560, 2, True, 'auto', 'yes')

    def test_readiness_never_equates_vm_liveness_to_guest_boot(self):
        with patch('desktop.call_runtime', return_value=json.dumps({'state':'running', 'guest_ready':None})):
            self.assertIn('not verified', desktop.startup_status(None))
        with patch('desktop.call_runtime', return_value=json.dumps({'state':'starting', 'elapsed_seconds':12})):
            self.assertIn('12 s', desktop.startup_status(None))
        with patch('desktop.call_runtime', return_value=json.dumps({'state':'bogus'})):
            with self.assertRaises(ValueError): desktop.startup_status(None)

    def test_profile_routes_all_actions_to_explicit_backend(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'profile.json'
            data = {'backend':'sdk-emulator-development','sdk_root':'sdk','avd':'jr',
                    'adb_serial':'127.0.0.1:5555','apps':[{'label':'Settings','component':'com.android.settings/.Settings'}]}
            path.write_text(json.dumps(data))
            profile = desktop.read_profile(path)
            self.assertEqual(profile.adb_server_port, 5038)
            for action in ('start','stop','status'):
                cmd = desktop.runtime_command(Path('/tmp/jr'), action, profile=profile)
                self.assertTrue(any(p.endswith('android_emulator.py') for p in cmd))
                self.assertIn('--sdk-root='+str(path.parent/'sdk'), cmd)
            data['adb_server_port'] = 5037
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError): desktop.read_profile(path)


if __name__ == '__main__': unittest.main(verbosity=2)
