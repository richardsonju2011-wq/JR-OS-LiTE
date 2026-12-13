"""Prototype input/qualification boundaries; not a Secure Boot runtime pass."""
import ast,importlib.util,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('secureboot_live',ROOT/'release/secureboot-live020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class SecureBootPrototypeTests(unittest.TestCase):
 def test_boot_metadata_replayed_after_all_file_mappings(self):
  tree=ast.parse((ROOT/'release/secureboot-live020.py').read_text())
  count=0
  for node in ast.walk(tree):
   if not isinstance(node,ast.List):continue
   words=[x.value if isinstance(x,ast.Constant) and isinstance(x.value,str) else None for x in node.elts]
   if words and words[0]=='xorriso' and 'replay' in words:
    self.assertGreater(words.index('replay'),max(i for i,x in enumerate(words) if x=='-map'))
    count+=1
  self.assertEqual(count,2)
 def test_unqualified_source_rejected_before_any_construction(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);source=root/'source';source.write_bytes(b'unqualified')
   with self.assertRaisesRegex(ValueError,'Unqualified source'):
    module.prepare(source,root/'assets',root/'work',root/'evidence')
   self.assertFalse((root/'work').exists())
 def test_signed_asset_pin_and_regular_input_enforced(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'asset';path.write_bytes(b'MZtest')
   module.signed_asset(path,module.digest(path))
   with self.assertRaises(ValueError):module.signed_asset(path,'0'*64)
   path.write_bytes(b'not PE')
   with self.assertRaises(ValueError):module.signed_asset(path,module.digest(path))
   with self.assertRaises(ValueError):module.digest(Path(d))
 def test_real_state_and_native_signature_rejection_required(self):
  text=(ROOT/'release/secureboot-live020.py').read_text()
  for required in ('OVMF_VARS_4M.ms.fd','OVMF_CODE_4M.secboot.fd',"values=={'SecureBoot':1,'SetupMode':0}",
                   "'[integrity]' in lock",'bad shim signature','JR_SB_UNEXPECTED_UNSIGNED_ACCEPTANCE',
                   "'signed_installer_qualified':False","'binary_publication':False"):
   self.assertIn(required,text)
  self.assertNotIn('--disable-shim-lock',text)
  self.assertNotIn('boot /live/unsigned',text)
  workflow=(ROOT/'.github/workflows/secureboot-live020.yml').read_text()
  self.assertIn('apt-get download shim-signed grub-efi-amd64-signed',workflow)
  self.assertIn('shim-helpers-amd64-signed shim-signed-common',workflow)
  self.assertIn('176372a6771300a7cc103e2461b891fa7dc0bd20',workflow)
  self.assertNotIn('privileged',workflow)
if __name__=='__main__':unittest.main()
