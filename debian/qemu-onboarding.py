"""Disposable VM: create its first account through the real upstream GIS UI."""
import json
import hashlib
import os
from pathlib import Path
import pwd
import subprocess
import time
import traceback
from qemu_probe import run as run_probe

reboot_state=Path('/var/lib/jr-onboarding-test.json')
reboot_requested=False
if reboot_state.is_file():
    os.execv('/usr/bin/python3',['python3','-B','/usr/bin/qemu-onboarding-resume.py'])

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
def call(*args,initial=True,check=True,**kwargs):
    timeout=kwargs.pop('timeout',25)
    result=run_probe([*HELPER,*(['--initial-setup'] if initial else []),*args],
        timeout=timeout,input_data=kwargs.pop('input',None),**kwargs)
    if check and result.returncode:
        raise RuntimeError('Probe failed: '+result.stderr[-1600:])
    return result
def wait_for(probe,label,seconds=180):
    end=time.monotonic()+seconds;last=None
    while time.monotonic()<end:
        try:
            value=probe()
            if value:return value
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:last=error
        time.sleep(2)
    raise RuntimeError('Timed out: '+label) from last
last_bridge_diagnostic=None
last_application_context=None
def widgets():
    global last_bridge_diagnostic,last_application_context
    context=json.loads(call('--describe').stdout)
    if (context.get('source') or {}).get('executable')!='/usr/libexec/gnome-initial-setup':return []
    if context!=last_application_context:
        print('JR_NATIVE_SETUP_APPLICATION_CONTEXT',json.dumps(context),flush=True)
        last_application_context=context
    result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--initial-setup',timeout=60)
    bridge='\n'.join(line for line in result.stderr.splitlines() if line.startswith('JR_INITIAL_SETUP_A11Y_BRIDGE'))
    if bridge and bridge!=last_bridge_diagnostic:
        print(bridge,flush=True);last_bridge_diagnostic=bridge
    return json.loads(result.stdout)
def click(widget):
    if widget['role'] in ('button','push button'):
        print('JR_NATIVE_BUTTON_ACTIVATE',widget['name'],flush=True)
    # GTK 4 X11 reported local (33,17) for the actual screen's Next button.
    # Use its normal accessibility action/focus, then real keyboard input;
    # no account/password API or backend completion is invoked directly.
    call('python3','-B','/usr/bin/qemu-accessible-widgets.py',
         '--activate' if widget['role'] in ('button','push button') else '--focus',
         input=json.dumps(widget))
def enter(widget,text):
    click(widget);call('xdotool','key','ctrl+a')
    call('xdotool','type','--clearmodifiers','--file','-',input=text)
def exists():
    try:pwd.getpwnam('jr-test');return True
    except KeyError:return False

try:
    assert not exists(),'First-account test was pre-provisioned'
    wait_for(lambda: call('xdotool','getdisplaygeometry',check=False).returncode==0,
             'native first-account display')
    # Normal per-session accessibility preference in this temporary setup
    # account; no lockdown, password, PAM or account policy is changed.
    call('gsettings','set','org.gnome.desktop.interface','toolkit-accessibility','true')
    page=wait_for(widgets,'native GNOME Initial Setup visible accessibility tree')
    print('JR_FIRST_ACCOUNT_NATIVE_UI_VISIBLE',flush=True)
    password=Path('/root/jr-ci-password').read_text().strip()
    account_entered=password_entered=timezone_entered=False
    end=time.monotonic()+600
    previous=None
    while time.monotonic()<end:
        page=wait_for(widgets,'next native provisioning page',seconds=30)
        fingerprint=[(w['name'],w['role'],w['enabled']) for w in page if w['name']][:55]
        if fingerprint!=previous:
            print('JR_FIRST_ACCOUNT_PAGE',json.dumps(fingerprint),flush=True);previous=fingerprint
        labels={w['name'].replace('_','').strip().lower() for w in page}
        fields=sorted([w for w in page if w['editable'] and w['focusable']],key=lambda w:(w['y'],w['x']))
        secrets=sorted([w for w in fields if w['password']],key=lambda w:(w['y'],w['x']))
        # GTK 4 GtkPasswordEntry uses TEXT_BOX, not the old PASSWORD_TEXT
        # role. GIS's actual AdwPasswordEntryRow labels identify the two
        # masked fields; never inspect their text or activate Show Password.
        native_password=next((w for w in fields if w['name']=='Password'),None)
        native_confirm=next((w for w in fields if w['name']=='Confirm Password'),None)
        if native_password is not None and native_confirm is not None:
            secrets=[native_password,native_confirm]
        if 'time zone' in labels and not timezone_entered and fields:
            enter(fields[0],'New York');time.sleep(3)
            call('xdotool','key','Down','Return')
            timezone_entered=True;time.sleep(3);continue
        if len(secrets)>=2 and not password_entered:
            enter(secrets[0],password);enter(secrets[1],password)
            password_entered=True;time.sleep(2);continue
        if 'about you' in labels and not account_entered:
            fields=[w for w in fields if not w['password']]
            full=next((w for w in fields if w['name']=='Full Name' or w['parent_name']=='Full Name'),None)
            assert full is not None,'Native Full Name entry is not accessible'
            enter(full,'JR Qualification');time.sleep(2)
            # GIS uses an editable GtkComboBoxText for Username. Resolve its
            # actual nested entry after the name has populated its choices;
            # the combo itself need not carry EDITABLE/FOCUSABLE states.
            page=widgets()
            combo=next((w for w in page if w['name']=='Username' and w['role']=='combo box'),None)
            fields=[w for w in page if w['editable'] and w['focusable'] and not w['password']]
            username=next((w for w in fields if w['name']=='Username' or w['parent_name']=='Username' or
                (combo is not None and len(w['trail'])>len(combo['trail']) and
                 w['trail'][:len(combo['trail'])]==combo['trail'])),None)
            assert username is not None and full['trail']!=username['trail'], 'Native Username combo has no distinct editable child'
            enter(username,'jr-test')
            account_entered=True;time.sleep(2);continue
        buttons=[w for w in page if w['role'] in ('push button','button') and w['enabled']]
        start=next((w for w in buttons if 'start using' in w['name'].replace('_','').lower()),None)
        if start:
            assert account_entered and password_entered,'Account/password pages were not completed'
            time.sleep(3);click(start);break
        next_button=next((w for w in buttons if w['name'].replace('_','').strip().lower() in ('next','start setup')),None)
        skip=next((w for w in buttons if w['name'].replace('_','').strip().lower()=='skip'),None)
        if next_button:time.sleep(3);click(next_button)
        elif skip:time.sleep(3);click(skip)  # only the upstream page's optional Skip action
        else:time.sleep(2)
    else:raise RuntimeError('Native account provisioning did not finish')
    wait_for(exists,'new human account')
    state=subprocess.check_output(['passwd','-S','jr-test'],text=True).split()
    assert state[1]=='P','Native account did not receive a password hash'
    groups=subprocess.check_output(['id','-nG','jr-test'],text=True).split()
    assert 'sudo' in groups,'Native first account is not an administrator'
    def selector():
        result=call('xdotool','search','--name','^JR desktop mode$',initial=False,check=False)
        return result.stdout.splitlines()[0] if result.returncode==0 else None
    window=wait_for(selector,'official first-login JR mode selector')
    call('xdotool','windowfocus','--sync',window,'key','Return',initial=False)
    wait_for(lambda: 'JR OS Lite Desktop' in call('xwininfo','-root','-tree',initial=False).stdout,
             'native JR Lite desktop after first-account password verification')
    print('JR_NATIVE_FIRST_ACCOUNT_PASSWORD_LOGIN_PASSED',flush=True)
    # The deployed wizard must actually appear, not just exist on disk.
    def wizard():
        result=call('xdotool','search','--name','^Welcome to JR OS Lite$',initial=False,check=False)
        return result.stdout.splitlines()[0] if result.returncode==0 else None
    window=wait_for(wizard,'JR first-time setup autostart')
    time.sleep(4)
    call('xdotool','windowclose',window,initial=False)
    call('--user-scope','python3','-B','/usr/bin/qemu-setup-ui.py',initial=False,timeout=120)
    account=pwd.getpwnam('jr-test')
    home=Path(account.pw_dir)
    sentinel=home/'Documents/jr-onboarding-shared.txt'
    sentinel.parent.mkdir(exist_ok=True)
    sentinel.write_text('JR first-account shared file survives actual reboot\n')
    os.chown(sentinel,account.pw_uid,account.pw_gid)
    os.chown(sentinel.parent,account.pw_uid,account.pw_gid)
    files={relative:hashlib.sha256((home/relative).read_bytes()).hexdigest() for relative in
        ('.config/jr-os-lite/setup.json','.config/jr-os-lite/desktop-mode.json','Documents/jr-onboarding-shared.txt')}
    reboot_state.write_text(json.dumps({'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text(),
        'uid':account.pw_uid,'files':files})+'\n')
    reboot_state.chmod(0o600)
    reboot_requested=True
    print('JR_FIRST_ACCOUNT_AND_SETUP_PASSED',flush=True)
except Exception:
    traceback.print_exc()
    print('JR_FIRST_ACCOUNT_FAILED',flush=True)
    initial_uid=pwd.getpwnam('gnome-initial-setup').pw_uid
    subprocess.run(['journalctl','-b','-u','gdm','-u',f'user@{initial_uid}','--no-pager'],check=False)
    subprocess.run(['ps','-eo','pid,ppid,user,stat,args'],check=False)
    for logfile in (Path('/run/gnome-initial-setup/.cache/gdm/session.log'),
                    Path('/run/gnome-initial-setup/.xsession-errors')):
        if logfile.is_file():print('JR_NATIVE_SETUP_LOG',str(logfile),logfile.read_text(errors='replace')[-24000:],flush=True)
    print('JR_NATIVE_SETUP_PROBE_CONTEXT',call('--describe',check=False).stdout,flush=True)
    raise
finally:
    subprocess.run(['systemctl','reboot' if reboot_requested else 'poweroff'],check=False)
