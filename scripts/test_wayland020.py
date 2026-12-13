"""Fixture contracts only; not evidence of a successful Wayland boot."""
import ast,importlib.util,json,subprocess,sys,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class WaylandTests(unittest.TestCase):
 def test_original_preserved_and_native_authentication_required(self):
  original=(ROOT/'debian/test-qemu.sh').read_bytes()
  helper=(ROOT/'debian/qemu-user-command.py').read_bytes()
  with tempfile.TemporaryDirectory() as d:
   base=Path(d)
   subprocess.run([sys.executable,'-B',str(ROOT/'release/prepare-wayland020.py'),str(ROOT),str(base/'fixture'),str(base/'reports')],check=True)
   script=(base/'fixture/debian/test-qemu.sh').read_text()
   active=script.split('cat > "$root/etc/gdm3/daemon.conf" <<EOF',1)[1].split('EOF',1)[0]
   self.assertNotIn('AutomaticLoginEnable=true',active)
   self.assertNotIn('WaylandEnable=false',active)
   self.assertNotIn('PreferredDisplayServer',active)
   self.assertIn('qemu_keyboard020.py',script)
   self.assertIn('SessionType=wayland',script)
   self.assertIn('wayland wayland >',script)
   self.assertIn('cmp /product/debian/jr-gnome.desktop',script)
   self.assertIn('JR_GNOME_WAYLAND_AUTHENTICATED',script)
   self.assertIn('qemu-wayland020.py',script)
   self.assertIn('Type=simple',script)
   self.assertIn('StandardOutput=tty',script)
   self.assertIn('TTYPath=/dev/%s',script)
   self.assertIn('e2fsck -fn',script)
   self.assertIn('amd64) wayland_gpu_args=(-vga none -device virtio-vga',script)
   self.assertIn('arm64) wayland_gpu_args=(-device virtio-gpu-pci',script)
   modified=(base/'fixture/debian/qemu-user-command.py').read_text();ast.parse(modified)
   self.assertIn("'WAYLAND_DISPLAY'",modified)
   scope=json.loads((base/'reports/scope.json').read_text())
   self.assertFalse(scope['product_registration_qualified'])
  self.assertEqual((ROOT/'debian/test-qemu.sh').read_bytes(),original)
  self.assertEqual((ROOT/'debian/qemu-user-command.py').read_bytes(),helper)
 def test_native_protocol_ui_and_fail_closed_power_scope(self):
  source=(ROOT/'release/qemu-wayland020.py').read_text();ast.parse(source)
  self.assertLess(source.index("raise PermissionError"),source.index('try:'))
  self.assertIn("sessions[0]['Type']=='wayland'",source)
  self.assertIn("info.st_uid==uid",source)
  self.assertIn("stat.S_ISSOCK",source)
  self.assertIn('pam_unix(gdm-password:auth): authentication failure',source)
  self.assertIn("w.get('role') in ('frame','window')",source)
  self.assertNotIn('chpasswd',source)
  self.assertIn("call('--user-scope','gdbus'",source)
  self.assertIn('JR_WAYLAND_OWN_SESSION_PREFERENCE_AUTHORIZED',source)
  self.assertIn("for mode in ('lite','gnome','lite','gnome')",source)
  self.assertIn('save_login_selection',source)
  self.assertIn('No actual logout/login boundary',source)
  self.assertIn('JR_WAYLAND_WIDGET_OBSERVER_FAILURE',source)
  self.assertIn('JR_WAYLAND_FAILED_GREETER_CONTEXT',source)
 def test_virtual_keyboard_rejects_non_qemu_before_input_access(self):
  spec=importlib.util.spec_from_file_location('qa_keyboard',ROOT/'release/qemu-keyboard020.py')
  module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  with patch.object(module.subprocess,'check_output',return_value='none\n'),patch.object(module.os,'open') as opened:
   with self.assertRaises(PermissionError):module.Keyboard()
   opened.assert_not_called()
  self.assertEqual(len(module.LETTERS),26)
  self.assertEqual(module.character('a'),30)
  with self.assertRaises(ValueError):module.character('\n')
if __name__=='__main__':unittest.main()
