"""Trial an observed full Debian AppStream data ID, without keyword lookup."""
import ast,difflib,hashlib,json,subprocess,sys
from pathlib import Path
source,destination,reports=map(Path,sys.argv[1:])
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-browser-catalog-trial.py')),str(source),str(destination),str(reports)],check=True)
record=json.loads((reports/'fixture-provenance.json').read_text(encoding='utf-8'))
for name in ('app-center-browser-trial.py','qemu-app-center.py'):
    p=destination/name;original=p.read_bytes();text=original.decode('utf-8')
    if name=='app-center-browser-trial.py':
        needle="'--details='+BROWSERS[browser][1]"
        replacement="'--details=system/package/debian-trixie-main/'+BROWSERS[browser][1]+'/*'"
        key='app_center.py'
    else:
        needle="call('gnome-software','--details='+APPLICATION)"
        replacement="call('gnome-software','--details=system/package/debian-trixie-main/'+APPLICATION+'/*')"
        key=name
    if text.count(needle)!=1:raise ValueError('Review original browser entry again: '+name)
    updated=text.replace(needle,replacement);ast.parse(updated);p.write_text(updated,encoding='utf-8',newline='\n')
    record['fixtures'][key]['before_direct_id_sha256']=hashlib.sha256(original).hexdigest()
    record['fixtures'][key]['trial_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    (reports/(name+'.direct-id.patch')).write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='canonical-id-trial',tofile='observed-full-data-id-trial')),encoding='utf-8',newline='\n')
record['scope']+=' Explicit full data ID observed in the failed ARM native log, for this configured Debian trixie/main trial only. Tests whether supported app-create avoids keyword-query backlog. Same original 240-second assertion; no retry, timeout extension, prewarming, transaction/authentication changes or production adoption.'
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
