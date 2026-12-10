"""Exercise real tar streams, date-only proof, and credential/link rejection."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('shadow_audit',Path(__file__).with_name('audit-archive-shadow.py'))
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class AuditTests(unittest.TestCase):
    def test_actual_archive_read_only_and_exact_date_proof(self):
        new=b'root:!*:20797:0:99999:7:::\nservice:!:19000::::::\n'
        old=new.replace(b':20797:',b':20792:')
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'input.tar'
            with tarfile.open(path,'w') as archive:
                member=tarfile.TarInfo('./etc/shadow');member.size=len(new)
                archive.addfile(member,io.BytesIO(new))
            before=hashlib.sha256(path.read_bytes()).hexdigest()
            report=module.audit(path,{'etc/shadow':hashlib.sha256(old).hexdigest()})
            self.assertEqual(before,hashlib.sha256(path.read_bytes()).hexdigest())
            proof=report['files']['etc/shadow']['date_only_reference_matches'][0]
            self.assertEqual(proof['changed_accounts'],['root'])
            self.assertEqual(proof['restores_reference_sha256'],hashlib.sha256(old).hexdigest())
            self.assertNotIn('!*',json.dumps(report))

    def test_credential_fields_are_rejected_without_echoing_them(self):
        secret='!$6$do-not-publish'
        with self.assertRaises(ValueError) as error:
            module.describe(('root:'+secret+':20797:0:99999:7:::\n').encode(),'unused')
        self.assertNotIn(secret,str(error.exception))

    def test_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'input.tar'
            with tarfile.open(path,'w') as archive:
                member=tarfile.TarInfo('etc/shadow');member.type=tarfile.SYMTYPE
                member.linkname='/etc/shadow';archive.addfile(member)
            with self.assertRaises(ValueError):module.audit(path,{'etc/shadow':'unused'})


if __name__=='__main__':unittest.main(verbosity=2)
