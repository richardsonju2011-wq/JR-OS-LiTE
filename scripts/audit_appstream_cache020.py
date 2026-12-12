"""Read only the public local-AppStream cache in two rootfs archives."""
import hashlib,json,tarfile
from pathlib import Path

MEMBER='./var/cache/swcatalog/cache/C-local-metainfo.xb'
def read_cache(path):
    with tarfile.open(path,'r:gz') as archive:
        matches=[m for m in archive.getmembers() if m.name==MEMBER]
        if len(matches)!=1 or not matches[0].isfile() or matches[0].size>32*1024*1024:
            raise ValueError('Expected one bounded regular public metadata cache')
        with archive.extractfile(matches[0]) as stream:return stream.read()
def compare(first,second):
    left,right=read_cache(first),read_cache(second)
    changed=0;offsets=[]
    for i,(a,b) in enumerate(zip(left,right)):
        if a!=b:
            changed+=1
            if len(offsets)<32:offsets.append(i)
    return {'member':MEMBER,'scope':'Public compiled application metadata only; no credentials or filesystem extraction',
        'lengths':[len(left),len(right)],'sha256':[hashlib.sha256(v).hexdigest() for v in (left,right)],
        'first_64_bytes_hex':[v[:64].hex() for v in (left,right)],
        'changed_same_offset_bytes':changed,'first_changed_offsets':offsets,
        'equal_after_first_128_bytes':left[128:]==right[128:]}
if __name__=='__main__':
    import sys
    print(json.dumps(compare(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
