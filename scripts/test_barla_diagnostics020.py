"""Diagnostic contracts only; not physical boot or VM qualification."""
import ast,importlib.util,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('barla',ROOT/'release/build-barla-diagnostics020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class BarlaDiagnosticsTests(unittest.TestCase):
 def test_physical_menus_never_select_selftest_or_serial_only_output(self):
  text=module.menus();entries=text.split('menuentry ')[1:]
  self.assertEqual(len(entries),5)
  for entry in entries[:2]:
   self.assertIn('jr.boottrace',entry);self.assertNotIn('jr.selftest',entry)
   self.assertNotIn('console=ttyS0',entry)
   for flag in ('nopersistence','noswap','live-media=/dev/disk/by-label/JR_LITE_020','systemd.gpt_auto=0'):
    self.assertIn(flag,entry)
  self.assertIn('systemd.unit=multi-user.target',entries[0])
  self.assertNotIn('systemd.unit=',entries[1])
  self.assertIn('POWERS OFF',entries[-1]);self.assertIn('jr.selftest',entries[-1])
 def test_hooks_parse_and_do_not_mount_or_open_block_devices(self):
  with tempfile.TemporaryDirectory() as d:
   for stage in ('init-top','init-premount','live-top','live-premount','live-bottom','init-bottom'):
    text=module.hook(stage);p=Path(d)/(stage+'.sh');p.write_text(text,newline='\n')
    import os
    shell='C:/Program Files/Git/bin/bash.exe' if os.name=='nt' else 'sh'
    subprocess.run([shell,'-n',str(p)],check=True)
    self.assertIn('JR_BARLA_STAGE '+stage,text)
    self.assertNotIn('mount -',text);self.assertNotIn('/dev/sda',text);self.assertNotIn('/dev/mmcblk',text)
 def test_observer_preserves_authentication_and_does_not_power_off(self):
  observer=(ROOT/'release/boottrace020.sh').read_text()
  for unsafe in ('systemctl poweroff','systemctl reboot','systemctl stop','mount -','modprobe','chpasswd','usermod','/bin/bash'):
   self.assertNotIn(unsafe,observer)
  self.assertIn('JR_BARLA_TRACE_COMPLETE',observer)
  builder=(ROOT/'release/build-barla-diagnostics020.py').read_text();ast.parse(builder)
  for protected in ('etc/shadow','etc/pam.d/gdm-password','20-jr-live-storage.conf','Original initramfs driver/firmware member lost'):
   self.assertIn(protected,builder)
  self.assertIn('DefaultDependencies=no',builder);self.assertIn('Type=simple',builder)
 def test_graphics_candidate_preserves_security_and_requires_firmware_inventory(self):
  builder=(ROOT/'release/build-barla-diagnostics020.py').read_text()
  self.assertIn('firmware-amd-graphics=20250410-2',builder)
  self.assertIn('Firmware redistribution license missing',builder)
  self.assertIn('AMD-firmware-SHA256SUMS.txt',builder)
  self.assertNotIn('--allow-unauthenticated',builder)
  self.assertIn("run('chroot',root,'dpkg','--install'",builder)
  self.assertNotIn("run('chroot',root,'apt-get'",builder)
  workflow=(ROOT/'.github/workflows/barla-graphics020.yml').read_text()
  self.assertIn('JR_BARLA_GRAPHICS=1',workflow)
  self.assertIn('check-hybrid-iso020.py',workflow)
  self.assertIn('test-live-amd64.py',workflow)
  self.assertIn('test-barla-text020.py',workflow)
  self.assertIn('ln /out/JR-OS-LiTE-x86_64-BARLA-Graphics.iso /out/JR-OS-LiTE-x86_64-BARLA-Diagnostic.iso',workflow)
  observer=(ROOT/'release/boottrace020.sh').read_text()
  self.assertIn('/sys/class/drm/card[0-9]',observer)
  self.assertIn('/sys/class/drm/card*-*/status',observer)
 def test_retained_private_iso_uses_release_id_and_validates_digest(self):
  workflow=(ROOT/'.github/workflows/barla-diagnostics020.yml').read_text()
  self.assertIn('releases/480712057',workflow)
  self.assertIn('application/octet-stream',workflow)
  self.assertIn(module.BASE_SHA,workflow)
  self.assertNotIn('gh release download',workflow)
if __name__=='__main__':unittest.main()
