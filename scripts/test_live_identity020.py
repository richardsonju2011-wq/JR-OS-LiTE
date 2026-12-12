"""Actual staged files/links; no host identity changes or boot claims."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('live_identity', ROOT / 'release/normalize-live-state020.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


@unittest.skipIf(os.name == 'nt', 'Actual POSIX symlink qualification requires Linux')
class IdentityTests(unittest.TestCase):
    def tree(self, root):
        (root / 'etc').mkdir()
        (root / 'var/lib/dbus').mkdir(parents=True)
        (root / 'etc/machine-id').write_bytes(b'')
        (root / 'var/lib/dbus/machine-id').write_bytes(b'a' * 32 + b'\n')
        (root / 'etc/ld.so.cache').write_bytes(b'unchanged runtime fixture')

    def test_template_reset_is_idempotent_and_preserves_runtime_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); self.tree(root)
            first = module.normalize(root)
            self.assertEqual(first, module.normalize(root))
            self.assertEqual((root / 'etc/machine-id').read_bytes(), b'')
            self.assertEqual(str((root / 'var/lib/dbus/machine-id').readlink()), '/etc/machine-id')
            self.assertEqual((root / 'etc/ld.so.cache').read_bytes(), b'unchanged runtime fixture')

    def test_external_symlink_is_rejected_before_identity_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); self.tree(root)
            leaf = root / 'var/lib/dbus/machine-id'
            leaf.unlink(); leaf.symlink_to('/unrelated/identity')
            (root / 'etc/machine-id').write_bytes(b'b' * 32)
            with self.assertRaises(ValueError): module.normalize(root)
            self.assertEqual((root / 'etc/machine-id').read_bytes(), b'b' * 32)

    def test_hard_linked_system_identity_is_not_truncated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); self.tree(root)
            (root / 'etc/machine-id').write_bytes(b'c' * 32)
            os.link(root / 'etc/machine-id', root / 'other-file')
            with self.assertRaises(ValueError): module.normalize(root)
            self.assertEqual((root / 'other-file').read_bytes(), b'c' * 32)


if __name__ == '__main__':
    unittest.main()
