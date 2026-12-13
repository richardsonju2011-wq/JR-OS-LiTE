"""Metadata parser fixtures, never bootable OS images or boot evidence."""
import importlib.util,struct,tempfile,unittest,uuid,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('hybrid',ROOT/'release/check-hybrid-iso020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def fixture(path):
    sectors=1024;image=bytearray(sectors*512);image[510:512]=b'\x55\xaa'
    image[450]=0xee;struct.pack_into('<II',image,454,1,sectors-1)
    table=bytearray(128*128)
    table[:16]=uuid.UUID('c12a7328-f81f-11d2-ba4b-00a0c93ec93b').bytes_le
    table[16:32]=uuid.UUID(int=2).bytes_le;struct.pack_into('<QQ',table,32,320,383)
    table[56:76]='EFI System'.encode('utf-16-le')
    for current,alternate,entries in [(1,sectors-1,2),(sectors-1,1,sectors-33)]:
        header=bytearray(struct.pack('<8sIIIIQQQQ16sQIII',b'EFI PART',0x10000,92,0,0,current,alternate,34,sectors-34,uuid.UUID(int=1).bytes_le,entries,128,128,zlib.crc32(table)))
        struct.pack_into('<I',header,16,zlib.crc32(header));image[current*512:current*512+92]=header
        image[entries*512:entries*512+len(table)]=table
    for sector,kind in [(16,1),(17,0),(18,255)]:
        start=sector*2048;image[start]=kind;image[start+1:start+7]=b'CD001\x01'
    start=16*2048;image[start+40:start+72]=b'JR_LITE_020'.ljust(32,b' ')
    struct.pack_into('<I',image,start+80,sectors//4);struct.pack_into('>I',image,start+84,sectors//4)
    start=17*2048;image[start+7:start+39]=b'EL TORITO SPECIFICATION'.ljust(32,b'\0');struct.pack_into('<I',image,start+71,20)
    catalog=bytearray(2048);catalog[0]=1;catalog[30:32]=b'\x55\xaa';struct.pack_into('<H',catalog,28,(-sum(struct.unpack('<16H',catalog[:32])))%65536)
    catalog[32]=0x88;struct.pack_into('<HI',catalog,38,4,64)
    catalog[64]=0x91;catalog[65]=0xef;struct.pack_into('<H',catalog,66,1)
    catalog[96]=0x88;struct.pack_into('<HI',catalog,102,64,80)
    image[20*2048:21*2048]=catalog;path.write_bytes(image)

class HybridTests(unittest.TestCase):
 def test_matching_gpt_el_torito_extents_and_crc(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'metadata.fixture';fixture(p);out=module.inspect(p)
   self.assertTrue(out['gpt_nonoverlap']);self.assertTrue(out['efi_partition_matches_boot_image'])
   self.assertEqual({b['platform'] for b in out['boot_entries']},{0,239})
   self.assertFalse(out['physical_writer_qualified'])
 def test_corrupt_primary_backup_and_boot_catalog_rejected(self):
  for offset in (512+16,1023*512+16,20*2048+28):
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'metadata.fixture';fixture(p);data=bytearray(p.read_bytes());data[offset]^=1;p.write_bytes(data)
    with self.assertRaises(ValueError):module.inspect(p)
if __name__=='__main__':unittest.main()
