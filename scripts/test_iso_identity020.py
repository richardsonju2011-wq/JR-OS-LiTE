"""Actual file identity changes, not simulated OS boot qualification."""
import importlib.util,tempfile,unittest,uuid
from pathlib import Path
spec=importlib.util.spec_from_file_location('identity',Path(__file__).resolve().parents[1]/'release/iso-identity020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class IdentityTests(unittest.TestCase):
    def test_actual_payload_bytes_define_stable_distinct_guid(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name in module.PAYLOAD:
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(name.encode())
            first=module.identity(root)
            self.assertEqual(first,module.identity(root))
            self.assertEqual(uuid.UUID(first['gpt_disk_guid']).version,5)
            (root/module.PAYLOAD[0]).write_bytes(b'changed payload fixture')
            self.assertNotEqual(first['gpt_disk_guid'],module.identity(root)['gpt_disk_guid'])
    def test_missing_payload_is_not_given_an_image_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):module.identity(Path(directory))
if __name__=='__main__':unittest.main()
