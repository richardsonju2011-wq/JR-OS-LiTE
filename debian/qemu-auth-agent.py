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
print('JR_AUTH_AGENT_PROFILE',profile,'pid='+str(pid),'GDK_GL='+environment.get(b'GDK_GL',b'default').decode(),flush=True)
password=Path('/root/jr-ci-password').read_text().strip()
before=failures()
# A rejected privileged setup operation returns an incomplete wizard result.
# Retry the real operation in a fresh wizard instead of typing the correct
# password into a dialog whose original operation has already failed.
for attempt,secret in (('negative','invalid-'+password),('positive',password)):
    log=Path('/tmp/jr-auth-agent-setup-'+attempt+'.log')
    submitted=False
    with log.open('w') as output:
        task=subprocess.Popen([*HELPER,'--user-scope','python3','-B','/usr/bin/qemu-setup-ui.py'],stdout=output,stderr=output)
        end=time.monotonic()+240
        while task.poll() is None and time.monotonic()<end:
            if not submitted:
                result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--passwords')
                secrets=[w for w in json.loads(result.stdout) if w['password'] and w['enabled']]
                if secrets:
                    call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--focus',input=json.dumps(secrets[0]))
                    call('xdotool','key','ctrl+a')
                    call('xdotool','type','--clearmodifiers','--file','-',input=secret)
                    call('xdotool','key','Return')
                    submitted=True
            time.sleep(2)
        print('JR_AUTH_AGENT_SETUP_ATTEMPT',attempt,'returncode='+str(task.poll()),flush=True)
        print(log.read_text()[-12000:],flush=True)
        if task.poll() is None:raise RuntimeError('Native setup authorization exceeded its finite bound')
    if not submitted:raise RuntimeError('Native authorization password dialog was not exercised')
    if attempt=='negative':
        if task.returncode==0 or failures()<=before:
            raise RuntimeError('Incorrect native password did not fail the actual setup operation')
        print('JR_AUTH_AGENT_ACTUAL_WRONG_PASSWORD_DENIED',flush=True)
    elif task.returncode:
        raise RuntimeError('Correct native authorization retry did not complete real setup')
print('JR_AUTH_AGENT_ACTUAL_CORRECT_AUTHORIZATION_PASSED',flush=True)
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
