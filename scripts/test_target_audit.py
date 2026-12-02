"""Fail closed on changed evidence; no repeated OS boot or physical tests."""
import shutil
from pathlib import Path
import tempfile
import unittest
from qualify_target import ROOT, audit


class TargetAuditTests(unittest.TestCase):
    def test_reused_evidence_never_releases_physical_binary(self):
        result = audit()
        self.assertTrue(result['offline_dt_ufs']['matched_controller_disabled'])
        self.assertIsNone(result['firmware']['current_usb_permission'])
        self.assertFalse(result['physical_boot_binary_release_authorized'])
        self.assertTrue(result['compatibility']['audio']['machine_rt5682s_binding'])

    def test_changed_candidate_or_upstream_source_requires_review(self):
        import json
        pins = json.loads((ROOT/'hardware/build016-evidence-pin.json').read_text())
        manifest = json.loads((ROOT/'hardware/build016-source/manifest.json').read_text())
        for changed in ('hardware/build015-evidence/isolation.json',
                        'hardware/build016-source/audio-mt8189-nau8825.c'):
            with self.subTest(changed=changed), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                paths = list(pins['files']) + ['hardware/build016-evidence-pin.json','hardware/build016-source/manifest.json']
                paths += ['hardware/build016-source/'+e['local_file'] for e in manifest['files']]
                for name in paths:
                    dest = root/name; dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(ROOT/name, dest)
                with (root/changed).open('ab') as stream: stream.write(b'changed')
                with self.assertRaises(ValueError): audit(root)


if __name__ == '__main__':
    unittest.main(verbosity=2)
