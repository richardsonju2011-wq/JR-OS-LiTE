"""Verify exact container-only inputs before omitting them from runtime tar."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

PINNED={
 'etc/apt/apt.conf.d/docker-clean':'484f60f8d215bf22008b5fe7dd8484350d7abd44655ea79accee79ce11976c81',
 'etc/dpkg/dpkg.cfg.d/docker-apt-speedup':'ab3af717d57cbbea36555833dc1ae031fa46750b879199ec579ee00be9aa0124',
 'usr/sbin/policy-rc.d':'21a8dca0d6a52cbac52cb7a86178d973616ffb42ea08747e6ff311659ab095e1',
}
EXCLUDE=('etc/dpkg/dpkg.cfg.d/docker-apt-speedup','usr/sbin/policy-rc.d')

def review(root):
    root=Path(root).resolve(strict=True);records=[]
    for name,expected in PINNED.items():
        p=root/name;info=p.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size>8192:
            raise ValueError('Review changed container input: '+name)
        data=p.read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError('Review changed container input: '+name)
        records.append({'file':name,'sha256':expected,'omit_from_runtime_archive':name in EXCLUDE})
    return {'scope':'Exact pinned build-container files only. Builder files remain unchanged. Omit force-unsafe-io and service-action suppression from runtime archive; do not remove unrelated policy. Not a runtime update/power-loss qualification.','files':records}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args();record=review(args.root)
    with args.report.open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(record,stream,indent=2);stream.write('\n')
    args.report.chmod(0o644)

if __name__=='__main__':main()
