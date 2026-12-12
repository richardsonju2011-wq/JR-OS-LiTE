"""Construction guard regressions; actual libcrack runs in live-image CI."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('jr_dictionary', ROOT / 'release/check-password-dictionary020.py')
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class DictionaryTests(unittest.TestCase):
    def tree(self, root):
        for suffix in ('hwm', 'pwd', 'pwi'):
            (root / ('cracklib_dict.' + suffix)).write_bytes(b'fixture, not a real dictionary')

    def test_requires_all_nonempty_dictionary_components(self):
        for suffix in ('hwm', 'pwd', 'pwi'):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory() as name:
                root = Path(name)
                self.tree(root)
                (root / ('cracklib_dict.' + suffix)).write_bytes(b'')
                with self.assertRaises(ValueError):
                    guard.validate(root, lambda *args: self.fail('Must fail before native call'))

    def test_missing_dictionary_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            with self.assertRaises(FileNotFoundError):
                guard.validate(Path(name), lambda *args: self.fail('Must fail before native call'))

    def test_native_failure_and_weak_acceptance_are_rejected(self):
        for failure in (None, b'error loading dictionary', b'cannot open dictionary'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as name:
                self.tree(Path(name))
                with self.assertRaises(ValueError):
                    guard.validate(Path(name), lambda *args: failure)

    def test_strong_rejection_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as name:
            self.tree(Path(name))
            with self.assertRaises(ValueError):
                guard.validate(Path(name), lambda *args: b'it is too simplistic')

    def test_both_positive_and_negative_native_results_required(self):
        calls = []
        def check(value, base):
            calls.append((value, base))
            return b'it is based on a dictionary word' if value == b'password' else None
        with tempfile.TemporaryDirectory() as name:
            self.tree(Path(name))
            result = guard.validate(Path(name), check)
            self.assertTrue(result['native_dictionary_ready'])
            self.assertFalse(result['authentication_policy_changed'])
            self.assertEqual(len(calls), 2)


if __name__ == '__main__':
    unittest.main()
