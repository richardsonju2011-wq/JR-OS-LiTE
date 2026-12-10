"""Read build-account dates from an archive; never export credential fields."""
import datetime
import hashlib
import json
from pathlib import Path
import sys
import tarfile

REFERENCE_DAY = str((datetime.date(2026, 12, 5)-datetime.date(1970, 1, 1)).days)
REFERENCES = {
    'etc/shadow':'83f249f89ab2da7772d3b310b7d0a7332f6000ad28fadf22ac0d98fc1fc02333',
    'etc/shadow-':'8bdc4e046309ccc1e943197ec9bcdb69efb2e1e28ef3541ca44528c871192b7f',
}


def describe(data, reference_hash):
    lines=data.splitlines(keepends=True)
    rows=[]
    for line in lines:
        fields=line.rstrip(b'\r\n').split(b':')
        if len(fields)!=9 or fields[1] not in (b'!',b'*',b'!!',b'!*'):
            raise ValueError('Audit accepts only locked accounts without credential data')
        rows.append({'name':fields[0].decode('ascii'),
                     'password_locked':True,'last_change_day':fields[2].decode('ascii')})
    proofs=[]
    for day in sorted({r['last_change_day'] for r in rows} - {REFERENCE_DAY, ''}):
        candidate=[];changed=[]
        for line,row in zip(lines,rows):
            parts=line.split(b':')
            if row['last_change_day']==day:
                parts[2]=REFERENCE_DAY.encode('ascii');changed.append(row['name'])
            candidate.append(b':'.join(parts))
        digest=hashlib.sha256(b''.join(candidate)).hexdigest()
        if digest==reference_hash:
            proofs.append({'changed_accounts':changed,'from_day':day,
                           'to_day':REFERENCE_DAY,'restores_reference_sha256':digest})
    return {'sha256':hashlib.sha256(data).hexdigest(),'accounts':rows,
            'reference_sha256':reference_hash,'date_only_reference_matches':proofs}


def audit(path, references=REFERENCES):
    found={}
    with tarfile.open(path,'r|*') as archive:
        for member in archive:
            name=member.name.removeprefix('./')
            if name not in references:continue
            if name in found or not member.isreg() or member.size>65536:
                raise ValueError('Expected one bounded regular account file')
            stream=archive.extractfile(member)
            if stream is None:raise ValueError('Missing account-file stream')
            found[name]=describe(stream.read(65537),references[name])
    if found.keys()!=references.keys():raise ValueError('Missing expected account files')
    return {'scope':'Read-only build-archive audit. Locked tokens and password fields are never exported; no hardware or authentication qualification.',
            'reference_source':'7ef517d / run 47496651542','files':found}


if __name__=='__main__':
    result=audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x',encoding='utf-8',newline='\n') as output:
        json.dump(result,output,indent=2);output.write('\n')
