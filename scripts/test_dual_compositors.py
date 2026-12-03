"""Actual compositor switch probe; not full LightDM/GNOME-session qualification."""
import json
from pathlib import Path
import subprocess
import time
from desktop_mode import remember,selected

out=Path('/out'); report={'scope':'Xvfb compositors, not complete authenticated desktop sessions','cycles':[]}
home=Path.home(); (home/'Documents').mkdir(exist_ok=True)
shared=home/'Documents/jr-shared-proof';shared.write_text('same home')
try:
    for mode,args in [('lite',['openbox']),('gnome',['gnome-shell','--x11','--replace']),('lite',['openbox'])]:
        remember(mode); assert selected()==mode
        started=time.monotonic()
        with (out/(mode+'-startup.log')).open('ab') as log:
            child=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
            try:
                time.sleep(20 if mode=='gnome' else 3)
                assert child.poll() is None, mode+' compositor exited'
                fields=Path(f'/proc/{child.pid}/status').read_text()
                rss=int(next(x.split()[1] for x in fields.splitlines() if x.startswith('VmRSS:')))
                subprocess.run(['scrot',str(out/(mode+'.png'))],check=True)
                report['cycles'].append({'mode':mode,'compositor_rss_kib':rss,'observation_seconds':time.monotonic()-started,
                                         'shared_file_preserved':shared.read_text()=='same home'})
            finally:
                if child.poll() is None:child.terminate()
                try:child.wait(timeout=15)
                except subprocess.TimeoutExpired:child.kill();child.wait()
    report['compositor_cycles_passed']=True
finally:
    (out/'compositor-results.json').write_text(json.dumps(report,indent=2)+'\n')
