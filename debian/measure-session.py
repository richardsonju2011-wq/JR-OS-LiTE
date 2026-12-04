"""Read-only, bounded whole-test-user process measurements inside disposable VM."""
import json
import os
from pathlib import Path
import pwd
import subprocess
import time

print('JR_METRICS_BEGIN', flush=True)
uid=pwd.getpwnam('jr-test').pw_uid
totals={}
group_ticks={}
latest=[]

def category(name,command):
    if name in ('Xorg','Xwayland'):return 'display_server'
    if (name in ('openbox','gnome-shell','gnome-shell-cal','gnome-session-b','gnome-session-c','jr-lite-session',
                 'jr-gnome-session','lxpolkit','xss-lock','i3lock')
            or name.startswith('mutter-') or '/gnome-shell/' in command
            or '/gsd-' in command or any('/'+module+'.py' in command for module in
               ('shell','desktop','desktop_mode','first_setup'))):return 'desktop'
    return 'other_user_services_and_apps'
def sample():
    rss=count=0
    groups={key:{'rss_kib_sum':0,'processes':0} for key in
            ('desktop','display_server','other_user_services_and_apps')}
    latest.clear()
    for directory in Path('/proc').glob('[0-9]*'):
        try:
            status=dict(line.split(':',1) for line in (directory/'status').read_text().splitlines())
            if int(status['Uid'].split()[0])!=uid:continue
            fields=(directory/'stat').read_text().rsplit(')',1)[1].split()
            key=(directory.name,fields[19])
            totals[key]=max(totals.get(key,0),int(fields[11])+int(fields[12]))
            resident=int(status.get('VmRSS','0 kB').split()[0])
            command=(directory/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
            group=category(status['Name'].strip(),command)
            group_ticks[key]=(group,totals[key])
            groups[group]['rss_kib_sum']+=resident;groups[group]['processes']+=1
            rss+=resident;count+=1
            latest.append({'pid':int(directory.name),'name':status['Name'].strip(),'rss_kib':resident,'group':group})
        except (OSError,KeyError,ValueError):pass
    for group,record in groups.items():
        record['cpu_seconds']=sum(ticks for name,ticks in group_ticks.values() if name==group)/os.sysconf('SC_CLK_TCK')
    memory=dict(line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())
    return {'monotonic':time.monotonic(),'rss_kib_sum':rss,'processes':count,'groups':groups,
            'whole_system_memtotal_kib':int(memory['MemTotal'].split()[0]),
            'whole_system_memavailable_kib':int(memory['MemAvailable'].split()[0]),
            'cpu_seconds':sum(totals.values())/os.sysconf('SC_CLK_TCK')}
samples=[]
for i in range(11):
    samples.append(sample())
    print('JR_METRICS_SAMPLE',i,samples[-1]['monotonic'],flush=True)
    if i<10:time.sleep(1)
marker=Path(f'/run/user/{uid}/jr-desktop-start.json')
mode=json.loads(marker.read_text())['mode'] if marker.is_file() else 'legacy-direct-lite'
result={'mode':mode,
        'classification_version':2,
        'scope':'all processes owned by isolated jr-test user; sum RSS, not PSS; excludes system services',
        'architecture':os.uname().machine,'samples':samples,
        'final_processes':latest,
        'rss_kib_max':max(s['rss_kib_sum'] for s in samples),
        'cpu_percent_one_core':100*(samples[-1]['cpu_seconds']-samples[0]['cpu_seconds'])/(samples[-1]['monotonic']-samples[0]['monotonic'])}
result['groups']={group:{
    'rss_kib_max':max(sample['groups'][group]['rss_kib_sum'] for sample in samples),
    'cpu_percent_one_core':100*(samples[-1]['groups'][group]['cpu_seconds']-samples[0]['groups'][group]['cpu_seconds'])/(samples[-1]['monotonic']-samples[0]['monotonic'])}
    for group in samples[0]['groups']}
result['memory_notice']='RSS sums include shared pages repeatedly; desktop excludes display server, external applications and other user/system services. Whole-system available RAM is a separate /proc/meminfo observation, not a desktop RSS total.'
preference=subprocess.run(['python3','-B','/usr/bin/qemu-user-command.py','gsettings','get',
                          'org.gnome.desktop.interface','enable-animations'],capture_output=True,text=True,timeout=15)
result['effective_enable_animations']=preference.stdout.strip() if preference.returncode==0 else 'unavailable'
print('JR_USER_METRICS '+json.dumps(result),flush=True)
