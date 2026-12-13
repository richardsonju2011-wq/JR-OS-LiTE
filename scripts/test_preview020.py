"""Preview fail-closed account/storage guards; no VM or hardware claim."""
import importlib.util,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('preview',ROOT/'release/preview-audit020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class PreviewTests(unittest.TestCase):
 def tree(self,root):
  files={'etc/shadow':'root:!:0:0:99999:7:::\n','etc/passwd':'root:x:0:0:root:/root:/bin/bash\n',
   'etc/gdm3/daemon.conf':'[daemon]\nRemoteLoginEnable=false\n',
   'usr/share/glib-2.0/schemas/99-jr-live.gschema.override':'[org.gnome.desktop.media-handling]\nautomount=false\nautomount-open=false\n',
   'usr/share/jr-installer/live-mode':''}
  for unit in ('e2scrub_all.timer','e2scrub_all.service','e2scrub_reap.service'):
   files[f'etc/systemd/system/{unit}.d/20-jr-live-storage.conf']='[Unit]\nConditionPathExists=!/usr/share/jr-installer/live-mode\n'
  for name,text in files.items():
   p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 def test_account_and_storage_guards_fail_closed(self):
  for changed,content in [('etc/shadow','root::0:0:99999:7:::\n'),('etc/passwd','tester:x:1000:1000::/home/tester:/bin/sh\n'),('etc/gdm3/daemon.conf','[daemon]\nAutomaticLoginEnable=true\n'),('usr/share/glib-2.0/schemas/99-jr-live.gschema.override','[org.gnome.desktop.media-handling]\nautomount=true\nautomount-open=false\n')]:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d);self.tree(root);self.assertTrue(module.safety(root)['root_locked'])
    (root/changed).write_text(content)
    with self.assertRaises(ValueError):module.safety(root)
 def test_regular_file_and_untrusted_path_guards(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   with self.assertRaises(ValueError):module.digest(root)
   with self.assertRaises(ValueError):module.root_file(root,'../outside')
 def test_draft_only_and_exact_frozen_input(self):
  text=(ROOT/'.github/workflows/developer-preview020.yml').read_text()
  self.assertIn('--draft --prerelease',text)
  self.assertIn(module.SHA,text)
  self.assertNotIn('--clobber',text)
  self.assertIn('Existing release preserved',text)
  self.assertIn('Built-Using',(ROOT/'release/preview-audit020.py').read_text())
if __name__=='__main__':unittest.main()
