"""Disposable VM: authenticate the newly provisioned account after real reboot."""
import hashlib
import json
from pathlib import Path
import pwd
import platform
import subprocess
import time
import traceback
from qemu_probe import run

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
state={}

def call(*args,greeter=False,check=True,timeout=30,input=None):
    result=run([*HELPER,*(['--greeter'] if greeter else []),*args],timeout=timeout,input_data=input)
    if check and result.returncode:raise RuntimeError(result.stderr[-1600:])
    return result

def wait_for(probe,label,seconds=180):
    end=time.monotonic()+seconds;last=None
    while time.monotonic()<end:
        try:
            value=probe()
            if value:return value
        except (OSError,ValueError,subprocess.SubprocessError,RuntimeError) as error:last=error
        time.sleep(2)
    raise RuntimeError('Timed out after reboot: '+label) from last

try:
    state=json.loads(Path('/var/lib/jr-onboarding-test.json').read_text())
    assert Path('/proc/sys/kernel/random/boot_id').read_text()!=state['boot_id'],'No real guest reboot occurred'
    assert pwd.getpwnam('jr-test').pw_uid==state['uid'],'Provisioned account changed'
    assert subprocess.check_output(['passwd','-S','jr-test'],text=True).split()[1]=='P'
    for relative,digest in state['files'].items():
        assert hashlib.sha256((Path('/home/jr-test')/relative).read_bytes()).hexdigest()==digest,'Persisted user state changed: '+relative
    print('JR_SETUP_REBOOT_DISK_STATE_PASSED',flush=True)
    # The actual failure capture shows this fixture's sole human account
    # selected at GDM. Its accessibility lookup can stall despite that visible
    # card. Use the normal keyboard route and require real PAM outcomes below;
    # neither an assumed coordinate nor a backend authentication API is used.
    wait_for(lambda:'GNOME Shell' in call('wmctrl','-m',greeter=True).stdout,
             'real GDM compositor')
    print('JR_SETUP_REBOOT_GREETER_CONTEXT',call('--describe',greeter=True).stdout.strip(),flush=True)
    def prepare_greeter_input():
        context=json.loads(call('--describe',greeter=True).stdout)
        source=context['source']
        if source is None or source['name']!='gnome-shell':return False
        result=call('xdotool','search','--onlyvisible','--pid',str(source['pid']),greeter=True,check=False)
        if result.returncode:
            # Clutter's stage need not publish _NET_WM_PID. A failed X11 PID
            # lookup is not a missing greeter or a failed authentication.
            print('JR_SETUP_REBOOT_STAGE_PID_PROPERTY_UNAVAILABLE',flush=True)
            print('JR_SETUP_REBOOT_ACTUAL_X11_TREE',call('xwininfo','-root','-tree',greeter=True).stdout[-10000:],flush=True)
            return True
        width,height=map(int,call('xdotool','getdisplaygeometry',greeter=True).stdout.split())
        candidates=[]
        for window in result.stdout.splitlines()[:16]:
            geometry=call('xdotool','getwindowgeometry','--shell',window,greeter=True,check=False)
            if geometry.returncode:continue
            values=dict(line.split('=',1) for line in geometry.stdout.splitlines() if '=' in line)
            area=int(values.get('WIDTH',0))*int(values.get('HEIGHT',0))
            if area>=width*height//2:candidates.append((area,window))
        if not candidates:
            print('JR_SETUP_REBOOT_NO_PID_MATCHED_FULLSCREEN_STAGE',flush=True)
            print('JR_SETUP_REBOOT_ACTUAL_X11_TREE',call('xwininfo','-root','-tree',greeter=True).stdout[-10000:],flush=True)
            return True
        window=max(candidates)[1]
        before=call('xdotool','getwindowfocus',greeter=True).stdout.strip()
        call('xdotool','windowfocus','--sync',window,greeter=True)
        after=call('xdotool','getwindowfocus',greeter=True).stdout.strip()
        assert int(after)==int(window),'Greeter stage did not receive actual X11 input focus'
        print('JR_SETUP_REBOOT_INPUT_FOCUS',json.dumps({'compositor_pid':source['pid'],
            'before_window':before,'focused_window':after,'verified_visible_owned_stage':True}),flush=True)
        return True
    wait_for(prepare_greeter_input,'real greeter input preparation')
    # The failed ARM capture still showed the user card: its compositor was
    # available well before the greeter finished loading. Keep ordinary input
    # but allow that observed TCG startup phase; actual PAM results remain
    # mandatory, so this delay alone can never qualify login.
    time.sleep(90)
    call('xdotool','key','Return',greeter=True)
    time.sleep(15 if platform.machine()=='aarch64' else 5)
    password=Path('/root/jr-ci-password').read_text().strip()
    # A wrong password must fail through actual PAM before the correct one.
    def failures():
        return subprocess.check_output(['journalctl','-b','-o','cat','--no-pager'],text=True).count('pam_unix(gdm-password:auth): authentication failure')
    before=failures()
    call('xdotool','type','--clearmodifiers','--file','-',greeter=True,input='invalid-'+password)
    call('xdotool','key','Return',greeter=True)
    wait_for(lambda:failures()>before,'actual PAM wrong-password rejection',seconds=60)
    assert subprocess.run(['pgrep','-u',str(state['uid']),'-x','openbox'],capture_output=True).returncode!=0
    print('JR_SETUP_REBOOT_WRONG_PASSWORD_DENIED',flush=True)
    time.sleep(5)
    call('xdotool','key','ctrl+a',greeter=True)
    call('xdotool','type','--clearmodifiers','--file','-',greeter=True,input=password)
    call('xdotool','key','Return',greeter=True)
    def selector():
        result=call('xdotool','search','--name','^JR desktop mode$',check=False)
        return result.stdout.splitlines()[0] if result.returncode==0 else None
    window=wait_for(selector,'remembered JR desktop selector after password login')
    call('xdotool','windowfocus','--sync',window,'key','Return')
    wait_for(lambda:'JR OS Lite Desktop' in call('xwininfo','-root','-tree').stdout,'remembered Lite desktop')
    assert subprocess.run(['pgrep','-u',str(state['uid']),'-x','gnome-shell'],capture_output=True).returncode!=0
    for relative,digest in state['files'].items():
        assert hashlib.sha256((Path('/home/jr-test')/relative).read_bytes()).hexdigest()==digest,'Login changed saved setup: '+relative
    for schema,key,expected in (('org.gnome.desktop.interface','enable-animations','false'),
                                ('org.gnome.software','download-updates','false')):
        assert call('gsettings','get',schema,key).stdout.strip()==expected
    automatic=call('gdbus','call','--system','--dest','org.freedesktop.Accounts',
        '--object-path','/org/freedesktop/Accounts/User'+str(state['uid']),
        '--method','org.freedesktop.DBus.Properties.Get','org.freedesktop.Accounts.User','AutomaticLogin')
    assert '<false>' in automatic.stdout,'Password-login preference did not survive reboot'
    time.sleep(5)
    assert call('xdotool','search','--name','^Welcome to JR OS Lite$',check=False).returncode!=0,'Completed setup relaunched'
    print('JR_SETUP_AUTHENTICATED_REBOOT_PERSISTENCE_PASSED',flush=True)
except Exception:
    traceback.print_exc()
    print('JR_SETUP_AUTHENTICATED_REBOOT_PERSISTENCE_FAILED',flush=True)
    subprocess.run(['ps','-eo','pid,ppid,uid,stat,comm'],check=False)
    subprocess.run(['journalctl','-b','-u','gdm','-u','user@'+str(state.get('uid','unknown')),'--no-pager'],check=False)
    raise
finally:
    subprocess.run(['systemctl','poweroff'],check=False)
