"""Actual tar/type/privacy tests for the read-only cache difference collector."""
import io,tarfile,tempfile,unittest
from pathlib import Path
from audit_appstream_cache020 import compare,MEMBER
class CacheAuditTests(unittest.TestCase):
    def archive(self,path,value,link=False):
        with tarfile.open(path,'w:gz') as out:
            secret=tarfile.TarInfo('./etc/shadow');secret.size=15;out.addfile(secret,io.BytesIO(b'never-read-this'))
            item=tarfile.TarInfo(MEMBER)
            if link:item.type=tarfile.SYMTYPE;item.linkname='./etc/shadow';out.addfile(item)
            else:item.size=len(value);out.addfile(item,io.BytesIO(value))
    def test_real_header_difference_is_scoped_to_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            a,b=Path(directory)/'a.tgz',Path(directory)/'b.tgz'
            self.archive(a,b'a'*128+b'public payload');self.archive(b,b'b'*128+b'public payload')
            result=compare(a,b)
            self.assertTrue(result['equal_after_first_128_bytes'])
            self.assertEqual(result['changed_same_offset_bytes'],128)
            self.assertNotIn('never-read-this',str(result))
    def test_symlink_cache_cannot_read_other_archive_members(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'a.tgz';self.archive(path,b'',link=True)
            with self.assertRaises(ValueError):compare(path,path)
if __name__=='__main__':unittest.main()
