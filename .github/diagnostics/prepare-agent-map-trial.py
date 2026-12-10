"""Add only per-file smaps accounting to an exact disposable PAM fixture."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import sys

source, destination, reports = map(Path, sys.argv[1:])
original=source.read_bytes()
if source.resolve()==destination.resolve() or destination.read_bytes()!=original:
    raise ValueError('Requires an unchanged separate disposable authorization fixture')
text=original.decode('utf-8').replace('\r\n','\n')
probe="""def agent_resident_pages():
    # smaps exposes accounting and mapping names, never process memory contents.
    # Aggregate away addresses; this is a disposable account, not owner data.
    import re
    result={};current=None
    for line in Path(f'/proc/{pid}/smaps').read_text().splitlines():
        if re.match(r'^[0-9a-f]+-[0-9a-f]+ ',line):
            fields=line.split(None,5)
            current=fields[5].strip() if len(fields)==6 else '[anonymous]'
            result.setdefault(current,{'Rss':0,'Pss':0,'Private_Dirty':0,'Shared_Clean':0})
        elif current is not None:
            key,separator,value=line.partition(':')
            if separator and key in result[current]:
                fields=value.split()
                if len(fields)!=2 or fields[1]!='kB' or not fields[0].isdigit():
                    raise ValueError('Unexpected smaps accounting units')
                result[current][key]+=int(fields[0])
    if not result:raise ValueError('No native agent memory mappings read')
    return result

print('JR_AGENT_RESIDENT_PAGES_BEFORE_AUTH',json.dumps(agent_resident_pages()),flush=True)
"""
needle="password=Path('/root/jr-ci-password').read_text().strip()"
if text.count(needle)!=1:raise ValueError('Original authentication fixture changed')
updated=text.replace(needle,probe+needle)
needle="print('JR_AUTH_AGENT_EXPERIMENT_COMPLETED native PAM controls passed; memory target not asserted',flush=True)"
if updated.count(needle)!=1:raise ValueError('Original native completion assertion changed')
updated=updated.replace(needle,"print('JR_AGENT_RESIDENT_PAGES_AFTER_AUTH',json.dumps(agent_resident_pages()),flush=True)\n"+needle)
ast.parse(updated)
reports.mkdir(parents=True,exist_ok=False)
destination.write_text(updated,encoding='utf-8',newline='\n')
(reports/'fixture.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),
    fromfile='qualified-authorization-fixture',tofile='read-only-page-accounting-fixture')),encoding='utf-8',newline='\n')
(reports/'fixture-provenance.json').write_text(json.dumps({'original_sha256':hashlib.sha256(original).hexdigest(),
    'trial_sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),
    'scope':'Read-only per-file RSS/PSS accounting before and after unchanged real native delayed wrong/correct PAM authorization. No memory contents/addresses exported, no optimization, agent restart, authentication/locking/policy or production changes. Full Lite RSS target remains independent.'},indent=2)+'\n',encoding='utf-8',newline='\n')
