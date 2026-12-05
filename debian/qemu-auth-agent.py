"""Disposable VM: actual native PAM authorization and read-only agent metrics."""
import json
from pathlib import Path
import subprocess
import time
from qemu_probe import run

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
def call(*args,input=None,check=True):
    result=run([*HELPER,*args],input_data=input,timeout=40)
    if check and result.returncode:raise RuntimeError(result.stderr[-2000:])
    return result

def failures():
    return subprocess.check_output(['journalctl','-b','--no-pager','-o','cat'],text=True).count('pam_unix(polkit-1:auth): authentication failure')

profile=Path('/etc/jr-test-auth-agent').read_text().strip()
if profile not in ('baseline','software'):raise ValueError('Unknown test profile')
uid=call('id','-u').stdout.strip()
if call('pgrep','-u',uid,'-x','gnome-shell',check=False).returncode==0:
    raise RuntimeError('Inactive GNOME desktop remains in the Lite measurement')
pid=int(call('pgrep','-u',uid,'-x','lxpolkit').stdout.strip())
environment=dict(item.split(b'=',1) for item in Path(f'/proc/{pid}/environ').read_bytes().split(b'\0') if b'=' in item)
if profile=='software' and environment.get(b'GDK_GL')!=b'disable':
    raise RuntimeError('Requested agent-only renderer profile was not applied')
if profile=='baseline' and environment.get(b'GDK_GL')==b'disable':
    raise RuntimeError('Stock baseline unexpectedly retained the production renderer override')
print('JR_AUTH_AGENT_PROFILE',profile,'pid='+str(pid),'GDK_GL='+environment.get(b'GDK_GL',b'default').decode(),flush=True)
password=Path('/root/jr-ci-password').read_text().strip()
before=failures();wrong=False;correct=False;acknowledged=False;prompt_time=None
log=Path('/tmp/jr-auth-agent-setup.log')
with log.open('w') as output:
    task=subprocess.Popen([*HELPER,'--user-scope','python3','-B','/usr/bin/qemu-setup-ui.py',
                           '--allow-authentication-retry'],stdout=output,stderr=output)
    end=time.monotonic()+240
    while task.poll() is None and time.monotonic()<end:
        result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--passwords')
        secrets=[w for w in json.loads(result.stdout) if w['password'] and w['enabled']]
        rejected=failures()>before
        if wrong and rejected and not acknowledged:
            # LXPolkit presents a real modal failure message before resetting
            # its password entry. A parent password field can remain showing
            # behind that dialog; typing there would lose the retry.
            result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--auth-dialogs')
            page=json.loads(result.stdout)
            errors=[w for w in page if 'Authentication failed!' in w['name'] and 'Wrong password?' in w['name']]
            buttons=[]
            if errors:
                error=max(errors,key=lambda w:len(w['trail']))
                dialogs=[w for w in page if w['role'] in ('dialog','alert','frame','window')
                         and error['trail'][:len(w['trail'])]==w['trail']]
                if dialogs:
                    dialog=max(dialogs,key=lambda w:len(w['trail']))
                    buttons=[w for w in page if w['name']=='OK' and w['role'] in ('button','push button')
                             and w['enabled'] and w['trail'][:len(dialog['trail'])]==dialog['trail']]
            if len(buttons)==1:
                call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--activate',input=json.dumps(buttons[0]))
                acknowledged=True
                print('JR_AUTH_AGENT_NATIVE_FAILURE_MESSAGE_ACKNOWLEDGED',flush=True)
            time.sleep(2)
            continue
        if secrets and (not wrong or (rejected and acknowledged and not correct)):
            if prompt_time is None:
                prompt_time=time.monotonic()
                # Exercise an actual human-length delay beyond GDBus's
                # implicit default; the product's finite timeout must cover it.
                time.sleep(30)
            call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--focus',input=json.dumps(secrets[0]))
            call('xdotool','key','ctrl+a')
            call('xdotool','type','--clearmodifiers','--file','-',input=password if wrong else 'invalid-'+password)
            call('xdotool','key','Return')
            if not wrong:wrong=True
            else:
                correct=True
                print('JR_AUTH_AGENT_ACTUAL_WRONG_PASSWORD_DENIED',flush=True)
        time.sleep(2)
    print('JR_AUTH_AGENT_SETUP_RESULT returncode='+str(task.poll()),flush=True)
    print(log.read_text()[-12000:],flush=True)
    if task.poll() is None:raise RuntimeError('Native setup authorization exceeded its finite bound')
    if task.returncode or not wrong or not correct or not acknowledged or failures()<=before:
        raise RuntimeError('Delayed actual native authorization/negative control did not complete')
print('JR_AUTH_AGENT_DELAYED_CORRECT_AUTHORIZATION_PASSED seconds='+str(time.monotonic()-prompt_time),flush=True)
if int(call('pgrep','-u',uid,'-x','lxpolkit').stdout.strip())!=pid:
    raise RuntimeError('Authorization agent was unexpectedly replaced')
time.sleep(10)
subprocess.run(['python3','-B','/usr/bin/measure-session.py'],check=True,timeout=45)
maps=Path(f'/proc/{pid}/maps').read_text().splitlines()
libraries=sorted({line.split()[-1] for line in maps if len(line.split())>=6 and '.so' in line.split()[-1]})
rollup=Path(f'/proc/{pid}/smaps_rollup').read_text()
print('JR_AUTH_AGENT_READ_ONLY_MEMORY',json.dumps({'profile':profile,'pid':pid,'libraries':libraries,
      'smaps_rollup':rollup,'scope':'Actual agent after native negative/positive authorization; not whole-system RAM or hardware performance.'}),flush=True)
print('JR_AUTH_AGENT_EXPERIMENT_COMPLETED native PAM controls passed; memory target not asserted',flush=True)
