"""Read-only ISO9660/El Torito/GPT checks on regular image files only."""
import argparse,json,stat,struct,sys,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from inspect_image import read_gpt,PARTITION_RANGE,EMPTY_GUID

def inspect(path,esp_output=None):
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size%512:raise ValueError('Aligned regular image required')
    size=info.st_size;last=size//512-1
    with path.open('rb') as f:
        f.seek(510)
        if f.read(2)!=b'\x55\xaa':raise ValueError('Missing boot-sector signature')
        primary=read_gpt(f,1,last);backup=read_gpt(f,last,last)
        if primary!=backup:raise ValueError('Primary/backup GPT differ')
        partitions=[];guids=set()
        for offset in range(0,len(primary.entries),primary.entry_size):
            kind,guid,start,end=PARTITION_RANGE.unpack_from(primary.entries,offset)
            if kind==EMPTY_GUID:continue
            if guid==EMPTY_GUID or guid in guids or not primary.first_usable<=start<=end<=primary.last_usable:raise ValueError('Invalid GPT range/GUID')
            guids.add(guid);name=primary.entries[offset+56:offset+128].decode('utf-16-le').split('\0',1)[0]
            partitions.append({'type_guid':str(uuid.UUID(bytes_le=kind)),'name':name,'first_lba':start,'last_lba':end})
        ranges=sorted((p['first_lba'],p['last_lba']) for p in partitions)
        if any(a[1]>=b[0] for a,b in zip(ranges,ranges[1:])):raise ValueError('GPT partition overlap')
        volume=None;catalog=None
        for sector in range(16,48):
            f.seek(sector*2048);record=f.read(2048)
            if record[1:6]!=b'CD001' or record[6]!=1:raise ValueError('Invalid ISO9660 descriptor')
            if record[0]==1:
                blocks=struct.unpack_from('<I',record,80)[0]
                if blocks!=struct.unpack_from('>I',record,84)[0] or blocks*2048>size:raise ValueError('ISO volume extent invalid')
                volume=record[40:72].decode('ascii').rstrip(' ')
            if record[0]==0 and record[7:39].rstrip(b'\0 ')==b'EL TORITO SPECIFICATION':catalog=struct.unpack_from('<I',record,71)[0]
            if record[0]==255:break
        if volume!='JR_LITE_020' or not catalog:raise ValueError('Missing live label/El Torito catalog')
        f.seek(catalog*2048);data=f.read(2048)
        if len(data)!=2048 or data[0]!=1 or data[30:32]!=b'\x55\xaa' or sum(struct.unpack('<16H',data[:32]))%65536:raise ValueError('Invalid El Torito validation checksum')
        boots=[]
        def entry(record,platform):
            if record[0]!=0x88:return
            count=struct.unpack_from('<H',record,6)[0];rba=struct.unpack_from('<I',record,8)[0]
            if record[1]!=0 or not count or not rba or rba*2048+count*512>size:raise ValueError('Invalid boot image extent')
            boots.append({'platform':platform,'rba':rba,'load_sectors':count})
        entry(data[32:64],data[1]);offset=64
        while offset+32<=len(data) and data[offset] in (0x90,0x91):
            final=data[offset]==0x91;platform=data[offset+1];count=struct.unpack_from('<H',data,offset+2)[0];offset+=32
            if not count or offset+count*32>len(data):raise ValueError('Invalid El Torito section')
            for unused in range(count):entry(data[offset:offset+32],platform);offset+=32
            if final:break
        if {b['platform'] for b in boots}!={0,0xef}:raise ValueError('BIOS and EFI entries required')
        esps=[p for p in partitions if p['type_guid']=='c12a7328-f81f-11d2-ba4b-00a0c93ec93b']
        if len(esps)!=1 or not any(b['platform']==0xef and b['rba']*4==esps[0]['first_lba'] for b in boots):raise ValueError('EFI GPT/El Torito extents disagree')
        if esp_output is not None:
            length=(esps[0]['last_lba']-esps[0]['first_lba']+1)*512
            if length>128*1024**2:raise ValueError('Unexpected ESP size')
            f.seek(esps[0]['first_lba']*512)
            with esp_output.open('xb') as out:
                while length:
                    block=f.read(min(length,1024*1024))
                    if not block:raise ValueError('Truncated ESP')
                    out.write(block);length-=len(block)
    return {'size_bytes':size,'iso_label':volume,'gpt_primary_backup_crc_valid':True,'gpt_nonoverlap':True,'partitions':partitions,
            'el_torito_checksum_valid':True,'boot_entries':boots,'efi_partition_matches_boot_image':True,'physical_writer_qualified':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('image',type=Path);p.add_argument('--esp-output',type=Path);a=p.parse_args()
    print(json.dumps(inspect(a.image,a.esp_output),indent=2))
