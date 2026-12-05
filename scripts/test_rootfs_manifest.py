"""Real archive diagnostics: content, metadata, links and atomic failure."""
import hashlib
import io
import json
import os
import stat
from pathlib import Path
import tarfile
import tempfile
import unittest
from rootfs_manifest import write_manifest


class ManifestTests(unittest.TestCase):
    def archive(self,path,entries):
        with tarfile.open(path,'w:gz') as archive:
            for name,data,kind in entries:
                member=tarfile.TarInfo(name);member.uid=123;member.gid=456;member.mode=0o640;member.mtime=1796083200
                member.type=kind
                if kind==tarfile.REGTYPE:
                    member.size=len(data);archive.addfile(member,io.BytesIO(data))
                else:
                    member.linkname=data;archive.addfile(member)

    def test_actual_contents_metadata_and_links_without_extraction(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);archive=root/'root.tar.gz';report=root/'report.jsonl'
            self.archive(archive,[('file',b'actual bytes',tarfile.REGTYPE),
                ('hard','file',tarfile.LNKTYPE),('symbol','/not/a/local/input',tarfile.SYMTYPE)])
            write_manifest(archive,report)
            header,file,hard,symbol=map(json.loads,report.read_text().splitlines())
            self.assertEqual(header['archive_sha256'],hashlib.sha256(archive.read_bytes()).hexdigest())
            self.assertEqual(file['sha256'],hashlib.sha256(b'actual bytes').hexdigest())
            self.assertEqual((file['uid'],file['gid'],file['mode'],file['mtime']),(123,456,0o640,1796083200))
            self.assertEqual(hard['linkname'],'file');self.assertNotIn('sha256',hard)
            self.assertEqual(symbol['linkname'],'/not/a/local/input');self.assertNotIn('sha256',symbol)
            self.assertFalse((root/'file').exists());self.assertFalse((root/'symbol').exists())

    @unittest.skipUnless(os.name=='posix','POSIX container-to-host report permissions')
    def test_report_is_readable_by_the_host_uploader(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);archive=root/'root.tar.gz';report=root/'report.jsonl'
            self.archive(archive,[('file',b'public report metadata',tarfile.REGTYPE)])
            write_manifest(archive,report)
            self.assertEqual(stat.S_IMODE(report.stat().st_mode),0o644)

    def test_content_difference_is_visible_and_repeat_is_identical(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);archive=root/'root.tar.gz';report=root/'report.jsonl'
            self.archive(archive,[('file',b'first',tarfile.REGTYPE)]);write_manifest(archive,report)
            first=report.read_bytes();write_manifest(archive,report);self.assertEqual(report.read_bytes(),first)
            self.archive(archive,[('file',b'other',tarfile.REGTYPE)]);write_manifest(archive,report)
            self.assertNotEqual(report.read_bytes(),first)

    def test_duplicate_failure_retains_existing_report(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);archive=root/'root.tar.gz';report=root/'report.jsonl'
            report.write_text('previous verified report\n')
            self.archive(archive,[('same',b'first',tarfile.REGTYPE),('same',b'other',tarfile.REGTYPE)])
            with self.assertRaisesRegex(ValueError,'Duplicate'):write_manifest(archive,report)
            self.assertEqual(report.read_text(),'previous verified report\n')
            self.assertEqual(list(root.glob('.rootfs-manifest-*')),[])


if __name__=='__main__':unittest.main(verbosity=2)
