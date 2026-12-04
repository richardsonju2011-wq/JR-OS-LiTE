"""Integrity/architecture unit fixtures only, not executable ELF or OS tests."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('atspi_compat', Path(__file__).with_name('install-atspi-compat.py'))
compat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compat)
VERSION = '2.56.2-1+deb13u2'

class ComponentIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.binary = self.root/'at-spi2-registryd'
        header = bytearray(20)
        header[:6] = b'\x7fELF\x02\x01'
        struct.pack_into('<H', header, 18, 183)
        self.binary.write_bytes(header)
        self.patch = self.root/'registration.patch'
        self.patch.write_bytes(b'Unit fixture, not a functional source patch\n')
        self.record = {'schema': 1, 'debian_source_version': VERSION,
                       'daemon_sha256': hashlib.sha256(header).hexdigest(),
                       'patch_sha256': hashlib.sha256(self.patch.read_bytes()).hexdigest()}
        self.save()

    def save(self):
        (self.root/'runtime.json').write_text(json.dumps(self.record))

    def test_matching_architecture_and_integrity_metadata(self):
        self.assertEqual(compat.validate_component(self.root, VERSION, 'arm64'), self.record)

    def test_binary_tampering_rejected_before_install(self):
        self.binary.write_bytes(self.binary.read_bytes()+b'changed')
        with self.assertRaisesRegex(ValueError, 'integrity'):
            compat.validate_component(self.root, VERSION, 'arm64')

    def test_patch_tampering_rejected(self):
        self.patch.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'integrity'):
            compat.validate_component(self.root, VERSION, 'arm64')

    def test_intact_wrong_architecture_rejected(self):
        with self.assertRaisesRegex(ValueError, 'architecture'):
            compat.validate_component(self.root, VERSION, 'amd64')

    def test_unsupported_installed_package_version_rejected(self):
        with self.assertRaisesRegex(ValueError, 'version'):
            compat.validate_component(self.root, VERSION+'different', 'arm64')

    def test_corrupt_elf_with_matching_hash_rejected(self):
        self.binary.write_bytes(b'not an ELF executable')
        self.record['daemon_sha256'] = hashlib.sha256(self.binary.read_bytes()).hexdigest()
        self.save()
        with self.assertRaisesRegex(ValueError, 'architecture'):
            compat.validate_component(self.root, VERSION, 'arm64')

    @unittest.skipUnless(os.name == 'posix', 'native symlink fixture requires POSIX')
    def test_symlink_component_rejected(self):
        self.binary.rename(self.root/'elsewhere')
        self.binary.symlink_to('elsewhere')
        with self.assertRaisesRegex(ValueError, 'integrity'):
            compat.validate_component(self.root, VERSION, 'arm64')

if __name__ == '__main__':
    unittest.main(verbosity=2)
