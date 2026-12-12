"""Derive reproducible non-secret disk identity from actual live payload bytes."""
import hashlib,json,stat,uuid
from pathlib import Path
PAYLOAD=('live/vmlinuz','live/initrd','live/filesystem.squashfs','boot/grub/grub.cfg')
def identity(root):
    hashes={}
    for name in PAYLOAD:
        path=root/name
        if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):raise ValueError('Regular payload required: '+name)
        value=hashlib.sha256()
        with path.open('rb') as stream:
            while data:=stream.read(1024*1024):value.update(data)
        hashes[name]=value.hexdigest()
    fingerprint=hashlib.sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {'payload_sha256':hashes,'gpt_disk_guid':str(uuid.uuid5(uuid.NAMESPACE_URL,'https://jr-os-lite.invalid/live/'+fingerprint)),
            'scope':'Reproducible media identifier, not a signature/security credential or boot qualification'}
if __name__=='__main__':
    import sys
    print(json.dumps(identity(Path(sys.argv[1])),indent=2))
