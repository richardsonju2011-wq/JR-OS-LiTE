"""Stream a report-only tar manifest without extracting or changing its files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tarfile
import tempfile


def write_manifest(archive, destination):
    archive, destination=Path(archive),Path(destination)
    with archive.open('rb') as source:
        digest=hashlib.file_digest(source,'sha256').hexdigest()
    descriptor,temporary=tempfile.mkstemp(prefix='.rootfs-manifest-',dir=destination.parent)
    try:
        # Reports contain digests/metadata, not contents. The uploader runs
        # as the host runner user rather than this build container's root.
        os.chmod(temporary,0o644)
        with os.fdopen(descriptor,'w',encoding='utf-8',newline='\n') as output:
            output.write(json.dumps({'schema':1,'archive_sha256':digest,
                'notice':'Report only; regular-file digests and archive metadata, no extraction or file contents.'},sort_keys=True)+'\n')
            names=set()
            with tarfile.open(archive,mode='r|gz') as contents:
                for member in contents:
                    if member.name in names:raise ValueError('Duplicate archive member: '+member.name)
                    names.add(member.name)
                    record={key:getattr(member,key) for key in
                            ('name','mode','uid','gid','uname','gname','size','mtime','linkname','devmajor','devminor')}
                    record['type']=member.type.decode('ascii')
                    record['pax_headers']=member.pax_headers
                    if member.isfile():
                        digest=hashlib.sha256();size=0
                        with contents.extractfile(member) as source:
                            while block:=source.read(1024*1024):digest.update(block);size+=len(block)
                        if size!=member.size:raise ValueError('Truncated archive member: '+member.name)
                        record['sha256']=digest.hexdigest()
                    # Symbolic/hard links are metadata only. Never follow them.
                    output.write(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n')
            output.flush();os.fsync(output.fileno())
        os.replace(temporary,destination)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path);parser.add_argument('destination',type=Path)
    arguments=parser.parse_args()
    write_manifest(arguments.archive,arguments.destination)
