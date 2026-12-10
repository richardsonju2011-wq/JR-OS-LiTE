"""Verify the build-only change preserves credentials, policy and file metadata."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('dates', Path(__file__).with_name('normalize-build-account-dates.py'))
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)


def records(day=b'20797'):
    return b'root:!*:20780:0:99999:7:::\n' + b''.join(
        name.encode()+b':!:'+day+b':0:99999:7:::\n' for name in sorted(module.ACCOUNTS)) + b'human:$6$fixture:20797:1:90:7:::\n'


class DateTests(unittest.TestCase):
    def test_only_allowlisted_date_fields_change_and_result_is_idempotent(self):
        before = records()
        after = module.normalized(before, module.ACCOUNTS)
        self.assertEqual(after, records(b'20792'))
        self.assertEqual(module.normalized(after, module.ACCOUNTS), after)
        self.assertIn(b'human:$6$fixture:20797:1:90:7:::', after)
        self.assertIn(b'root:!*:20780:0:99999:7:::', after)

    def test_service_credentials_and_missing_or_duplicate_accounts_rejected(self):
        first = sorted(module.ACCOUNTS)[0].encode()
        for data in (records().replace(first+b':!:', first+b':!$6$fixture:'),
                     records().replace(first+b':!:', first+b':$6$fixture:'),
                     records()+records().splitlines(keepends=True)[1],
                     records().replace(records().splitlines(keepends=True)[1], b'')):
            with self.subTest(data_length=len(data)):
                with self.assertRaises(ValueError): module.normalized(data, module.ACCOUNTS)

    @unittest.skipUnless(hasattr(os, 'O_NOFOLLOW'), 'Requires POSIX no-follow account-file semantics')
    def test_real_files_preserve_mode_owner_inode_and_validate_before_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root/'.dockerenv').touch(); (root/'etc').mkdir()
            passwd = b'root:x:0:0:root:/root:/bin/sh\n'+b''.join(
                name.encode()+f':x:{100+i}:100::/:/usr/sbin/nologin\n'.encode()
                for i,name in enumerate(sorted(module.ACCOUNTS)))
            (root/'etc/passwd').write_bytes(passwd)
            for name in ('shadow','shadow-'):
                (root/'etc'/name).write_bytes(records()); (root/'etc'/name).chmod(0o640)
            original = {name:(root/'etc'/name).stat() for name in ('shadow','shadow-')}
            (root/'etc/shadow-').write_bytes(b'invalid\n')
            with self.assertRaises(ValueError):module.normalize(root)
            self.assertEqual((root/'etc/shadow').read_bytes(), records())
            (root/'etc/shadow-').write_bytes(records())
            self.assertEqual(module.normalize(root), sorted(module.ACCOUNTS))
            for name in original:
                path = root/'etc'/name; current = path.stat(); previous = original[name]
                self.assertEqual(path.read_bytes(), records(b'20792'))
                self.assertEqual((current.st_mode,current.st_uid,current.st_gid,current.st_ino),
                                 (previous.st_mode,previous.st_uid,previous.st_gid,previous.st_ino))
            (root/'etc/shadow-').unlink(); (root/'etc/shadow-').symlink_to(root/'etc/shadow')
            with self.assertRaises(OSError):module.normalize(root)
            (root/'etc/shadow-').unlink(); os.link(root/'etc/shadow', root/'etc/shadow-')
            with self.assertRaises(ValueError):module.normalize(root)


if __name__ == '__main__':unittest.main(verbosity=2)
