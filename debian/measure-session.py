"""Read-only, bounded whole-test-user process measurements inside disposable VM."""
import json
import os
from pathlib import Path
import pwd
import time

print('JR_METRICS_BEGIN', flush=True)
uid=pwd.getpwnam('jr-test').pw_uid
totals={}
latest=[]
def sample():
    rss=count=0
    latest.clear()
    for directory in Path('/proc').glob('[0-9]*'):
        try:
            status=dict(line.split(':',1) for line in (directory/'status').read_text().splitlines())
            if int(status['Uid'].split()[0])!=uid:continue
            fields=(directory/'stat').read_text().rsplit(')',1)[1].split()
            key=(directory.name,fields[19])
            totals[key]=max(totals.get(key,0),int(fields[11])+int(fields[12]))
            resident=int(status.get('VmRSS','0 kB').split()[0])
            rss+=resident;count+=1
            latest.append({'pid':int(directory.name),'name':status['Name'].strip(),'rss_kib':resident})
        except (OSError,KeyError,ValueError):pass
    return {'monotonic':time.monotonic(),'rss_kib_sum':rss,'processes':count,
            'cpu_seconds':sum(totals.values())/os.sysconf('SC_CLK_TCK')}
samples=[]
for i in range(11):
    samples.append(sample())
    print('JR_METRICS_SAMPLE',i,samples[-1]['monotonic'],flush=True)
    if i<10:time.sleep(1)
result={'mode':json.loads(Path(f'/run/user/{uid}/jr-desktop-start.json').read_text())['mode'],
        'scope':'all processes owned by isolated jr-test user; sum RSS, not PSS; excludes system services',
        'architecture':os.uname().machine,'samples':samples,
        'final_processes':latest,
        'rss_kib_max':max(s['rss_kib_sum'] for s in samples),
        'cpu_percent_one_core':100*(samples[-1]['cpu_seconds']-samples[0]['cpu_seconds'])/(samples[-1]['monotonic']-samples[0]['monotonic'])}
print('JR_USER_METRICS '+json.dumps(result),flush=True)
