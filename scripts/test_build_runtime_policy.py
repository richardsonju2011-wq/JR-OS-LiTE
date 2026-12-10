"""Real file/archive regressions for narrowly excluded build-container policy."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from build_runtime_policy import EXCLUDE,review

BASE=Path(__file__).resolve().parents[1]
SOURCE=json.loads((BASE/'hardware/build020-evidence/container-policy-audit/pinned-base-config.json').read_text(encoding='utf-8'))['files']

def populate(root):
    for item in SOURCE:
        p=root/item['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(item['content'].encode())

class RuntimePolicyTests(unittest.TestCase):
    def test_exact_files_retained_in_builder_and_unknown_policy_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);populate(root);record=review(root)
            self.assertEqual({f['file'] for f in record['files'] if f['omit_from_runtime_archive']},set(EXCLUDE))
            for item in SOURCE:self.assertEqual(hashlib.sha256((root/item['path']).read_bytes()).hexdigest(),item['sha256'])
            p=root/EXCLUDE[1];p.write_text('# Custom owner policy: do not silently omit\nexit 0\n')
            with self.assertRaises(ValueError):review(root)
    @unittest.skipUnless(os.name=='posix','actual GNU tar and POSIX symlink check require Linux')
    def test_actual_tar_excludes_only_verified_container_files(self):
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);root=work/'root';root.mkdir();populate(root);review(root)
            kept=root/'etc/dpkg/dpkg.cfg.d/owner-policy';kept.write_text('# Preserve unrelated policy\n')
            archive=work/'runtime.tar'
            subprocess.run(['tar','-C',str(root),*["--exclude=./"+p for p in EXCLUDE],'-cf',str(archive),'.'],check=True)
            with tarfile.open(archive) as t:
                names=set(t.getnames())
                for name in EXCLUDE:self.assertNotIn('./'+name,names)
                self.assertIn('./etc/dpkg/dpkg.cfg.d/owner-policy',names)
                self.assertIn('./etc/apt/apt.conf.d/docker-clean',names)
            p=root/EXCLUDE[1];p.unlink();p.symlink_to(root/'etc/dpkg/dpkg.cfg.d/owner-policy')
            with self.assertRaises(ValueError):review(root)

if __name__=='__main__':unittest.main()
