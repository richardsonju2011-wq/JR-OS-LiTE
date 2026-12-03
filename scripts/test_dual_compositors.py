"""Actual compositor switch probe; not full LightDM/GNOME-session qualification."""
import json
from pathlib import Path
import subprocess
import time
import os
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
                deadline=time.monotonic()+90
                while time.monotonic()<deadline:
                    assert child.poll() is None, mode+' compositor exited'
                    if mode=='gnome':
                        ready=subprocess.run(['gdbus','call','--session','--dest','org.freedesktop.DBus','--object-path','/org/freedesktop/DBus','--method','org.freedesktop.DBus.NameHasOwner','org.gnome.Shell'],text=True,capture_output=True,timeout=3)
                        if 'true' in ready.stdout:break
                    else:
                        ready=subprocess.run(['xprop','-root','_NET_SUPPORTING_WM_CHECK'],text=True,capture_output=True,timeout=3)
                        if 'window id' in ready.stdout:break
                    time.sleep(.2)
                else:raise TimeoutError('Compositor ownership readiness timed out')
                startup=time.monotonic()-started
                def ticks():
                    fields=Path(f'/proc/{child.pid}/stat').read_text().rsplit(')',1)[1].split()
                    return (int(fields[11])+int(fields[12]))/os.sysconf('SC_CLK_TCK')
                before=ticks();begin=time.monotonic();time.sleep(10)
                cpu=100*(ticks()-before)/(time.monotonic()-begin)
                assert child.poll() is None, mode+' compositor exited'
                fields=Path(f'/proc/{child.pid}/status').read_text()
                rss=int(next(x.split()[1] for x in fields.splitlines() if x.startswith('VmRSS:')))
                subprocess.run(['scrot',str(out/(mode+'.png'))],check=True)
                report['cycles'].append({'mode':mode,'compositor_rss_kib':rss,'observation_seconds':time.monotonic()-started,
                                         'ownership_ready_seconds':startup,'cpu_percent_one_core':cpu,
                                         'shared_file_preserved':shared.read_text()=='same home'})
            finally:
                if child.poll() is None:child.terminate()
                try:child.wait(timeout=15)
                except subprocess.TimeoutExpired:child.kill();child.wait()
    report['compositor_cycles_passed']=True
finally:
    (out/'compositor-results.json').write_text(json.dumps(report,indent=2)+'\n')
