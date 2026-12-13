"""New payload identity guards; these tests do not qualify any OS boot."""
import hashlib,importlib.util,io,tarfile,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('current_plan',ROOT/'release/plan-current-obiwan020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class CurrentTests(unittest.TestCase):
 def fixture(self,root,kind='file'):
  source=root/'source';(source/'debian').mkdir(parents=True);(source/'scripts').mkdir()
  (source/'debian/build-rootfs.sh').write_text('for component in desktop; do\n')
  content=b'current runtime fixture';(source/'scripts/desktop.py').write_bytes(content)
  archive=root/'rootfs.tar.gz'
  with tarfile.open(archive,'w:gz') as tar:
   info=tarfile.TarInfo('./usr/share/jr-os-lite/desktop.py')
   if kind=='file':info.size=len(content);tar.addfile(info,io.BytesIO(content))
   elif kind=='missing':pass
   else:info.type=tarfile.SYMTYPE;info.linkname='/tmp/other';tar.addfile(info)
  return source,archive
 def test_new_source_requires_runtime_and_frozen_security_matches(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);source,archive=self.fixture(root);paths={}
   for name in ('config','reference','systemd_shared','systemd_core'):
    paths[name]=root/name;paths[name].write_bytes(name.encode())
   expected={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}
   expected.update(kernel='0'*64,rootfs='1'*64)
   kernel=root/'kernel';kernel.write_bytes(b'new test kernel')
   cert=root/'public-cert';cert.write_bytes(b'public test cert')
   result=module.plan(expected,paths,kernel,cert,archive,source)
   self.assertTrue(result['same_build_runtime_qualification_required'])
   self.assertFalse(result['kernel_qualified']);self.assertFalse(result['new_rootfs_qualified'])
   self.assertNotEqual(result['previous_rootfs_sha256'],result['current_rootfs_sha256'])
   paths['config'].write_bytes(b'unqualified changed security')
   with self.assertRaises(ValueError):module.plan(expected,paths,kernel,cert,archive,source)
 def test_missing_linked_or_changed_runtime_rejected(self):
  for kind in ('missing','linked','changed'):
   with self.subTest(kind=kind),tempfile.TemporaryDirectory() as d:
    source,archive=self.fixture(Path(d),kind if kind!='changed' else 'file')
    if kind=='changed':(source/'scripts/desktop.py').write_bytes(b'other source')
    with self.assertRaises(ValueError):module.verify_payload(archive,source)
if __name__=='__main__':unittest.main()
