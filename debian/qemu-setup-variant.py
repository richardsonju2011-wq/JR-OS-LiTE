"""Disposable VM: real optional login preferences, reboot and native locking."""
import hashlib
import json
from pathlib import Path
import subprocess
import time
from qemu_probe import run

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
state_path=Path('/var/lib/jr-setup-variant.json')
mode=Path('/etc/jr-test-mode').read_text().strip()
if mode not in ('lite','gnome'):raise ValueError('Unsupported actual desktop')

def call(*args,input=None,check=True,timeout=40):
    result=run([*HELPER,*args],input_data=input,timeout=timeout)
    if check and result.returncode:raise RuntimeError(result.stderr[-1600:])
    return result

def wait_for(probe,label,seconds=180):
    end=time.monotonic()+seconds;last=None
    while time.monotonic()<end:
        try:
            if probe():return
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:last=error
        time.sleep(2)
    raise RuntimeError('Timed out: '+label) from last

def process(name):
    return call('pgrep','-u',call('id','-u').stdout.strip(),'-x',name,check=False).returncode==0

def ready():
    if mode=='lite':return process('openbox') and not process('gnome-shell') and 'JR OS Lite Desktop' in call('xwininfo','-root','-tree').stdout
    return process('gnome-shell') and not process('openbox') and 'true' in call('gdbus','call','--session','--dest','org.gnome.SessionManager',
        '--object-path','/org/gnome/SessionManager','--method','org.gnome.SessionManager.IsSessionRunning').stdout

def property_value(name):
    uid=call('id','-u').stdout.strip()
    return call('gdbus','call','--system','--dest','org.freedesktop.Accounts',
        '--object-path','/org/freedesktop/Accounts/User'+uid,'--method','org.freedesktop.DBus.Properties.Get',
        'org.freedesktop.Accounts.User',name).stdout

password=Path('/root/jr-ci-password').read_text().strip()

def setup(automatic):
    path=Path('/tmp/jr-variant-setup-'+str(automatic)+'.log')
    dialogs=0
    with path.open('w') as output:
        args=[*HELPER,'--user-scope','python3','-B','/usr/bin/qemu-setup-ui.py',
              '--allow-authentication-retry','--desktop-mode',mode]
        if automatic:args.append('--enable-automatic-login')
        task=subprocess.Popen(args,stdout=output,stderr=output)
        end=time.monotonic()+240
        try:
            while task.poll() is None and time.monotonic()<end:
                if 'JR_SETUP_REAL_UI_PAGE 5' not in path.read_text():
                    time.sleep(1)
                    continue
                try:
                    page=json.loads(call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--passwords',timeout=60).stdout)
                except subprocess.TimeoutExpired:
                    print('JR_OPTIONAL_AUTH_READ_ONLY_PROBE_TIMEOUT_RETRY',flush=True)
                    continue
                fields=[w for w in page if w['password'] and w['enabled']]
                if fields:
                    call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--focus',input=json.dumps(fields[0]))
                    call('xdotool','key','ctrl+a')
                    call('xdotool','type','--clearmodifiers','--file','-',input=password)
                    call('xdotool','key','Return');dialogs+=1
                    if dialogs>3:raise RuntimeError('Native setup authorization did not complete')
                    time.sleep(4)
                time.sleep(2)
        finally:
            output.flush()
            print('JR_OPTIONAL_SETUP_NATIVE_LOG',automatic,path.read_text()[-12000:],flush=True)
        if task.poll()!=0:raise RuntimeError('Actual optional setup did not complete')
    if '<'+str(automatic).lower()+'>' not in property_value('AutomaticLogin'):
        raise RuntimeError('Native AccountsService login policy readback disagrees')
    return dialogs

wait_for(ready,'actual selected desktop')
if mode=='gnome':
    # Match the existing native GNOME fixture's finite TCG settling interval.
    # SessionManager readiness alone precedes completion of Shell startup.
    time.sleep(90)
    wait_for(ready,'GNOME after startup settling')
# Beginning a real user flow generates input; reset normal idle accounting
# without changing a timeout, inhibiting locking or attempting an unlock.
call('xdotool','key','Shift_L')
boot_id=Path('/proc/sys/kernel/random/boot_id').read_text()
home=Path('/home/jr-test')
if not state_path.exists():
    # The disposable initial GDM login is automatic. First prove an actual
    # password-authorized transition to password login, then use the real UI
    # to select the optional automatic behavior. Native policy may cache the
    # second authorization; never replace its decision with a test rule.
    if setup(False)<1:raise RuntimeError('Initial login-policy change did not exercise native authorization')
    setup(True)
    files={name:hashlib.sha256((home/name).read_bytes()).hexdigest() for name in
           ('.config/jr-os-lite/setup.json','.config/jr-os-lite/desktop-mode.json')}
    state_path.write_text(json.dumps({'boot_id':boot_id,'mode':mode,'files':files})+'\n')
    state_path.chmod(0o600)
    Path('/run/jr-setup-variant-reboot').touch()
    print('JR_OPTIONAL_AUTOLOGIN_REAL_SETUP_REQUESTED_REBOOT',mode,flush=True)
else:
    state=json.loads(state_path.read_text())
    if state['boot_id']==boot_id or state['mode']!=mode:raise RuntimeError('No matching actual guest reboot')
    for name,digest in state['files'].items():
        if hashlib.sha256((home/name).read_bytes()).hexdigest()!=digest:raise RuntimeError('Setup changed across reboot')
    record=json.loads((home/'.config/jr-os-lite/setup.json').read_text())
    if record['complete'] is not True or record['preferences']['automatic_login'] is not True:
        raise RuntimeError('Optional setup was not persisted')
    if '<true>' not in property_value('AutomaticLogin'):raise RuntimeError('Automatic login is not active')
    if subprocess.check_output(['passwd','-S','jr-test'],text=True).split()[1]!='P':
        raise RuntimeError('Account password protection changed')
    print('JR_OPTIONAL_AUTOLOGIN_ACTUAL_REBOOT_EXCLUSIVE_DESKTOP_PASSED',mode,flush=True)
    service='i3lock' if mode=='lite' else 'gdm-password'
    def failures():
        return subprocess.check_output(['journalctl','-b','--no-pager','-o','cat'],text=True).count('pam_unix('+service+':auth): authentication failure')
    if mode=='lite':
        call('sh','-c','test -n "$XDG_SESSION_ID" && loginctl lock-session "$XDG_SESSION_ID"')
        def locked():return process('i3lock')
    else:
        if call('gsettings','get','org.gnome.desktop.lockdown','disable-lock-screen').stdout.strip()!='false':
            raise RuntimeError('GNOME screen locking is disabled')
        call('gdbus','call','--timeout','50','--session','--dest','org.gnome.ScreenSaver','--object-path','/org/gnome/ScreenSaver',
             '--method','org.gnome.ScreenSaver.Lock',timeout=60)
        def locked():
            return 'true' in call('gdbus','call','--timeout','50','--session','--dest','org.gnome.ScreenSaver',
                '--object-path','/org/gnome/ScreenSaver','--method','org.gnome.ScreenSaver.GetActive',timeout=60).stdout
    wait_for(locked,'native screen lock',seconds=60)
    call('xdotool','key','Escape');time.sleep(3)
    if not locked():raise RuntimeError('Escape bypassed the native screen lock')
    if mode=='gnome':call('xdotool','key','Return');time.sleep(5)
    before=failures()
    call('xdotool','type','--delay','80','--clearmodifiers','--file','-',input='invalid-'+password)
    call('xdotool','key','Return')
    wait_for(lambda:failures()>before,'actual PAM wrong-password rejection',seconds=45)
    if not locked():raise RuntimeError('Incorrect password unlocked the session')
    print('JR_OPTIONAL_AUTOLOGIN_LOCK_ESCAPE_AND_WRONG_PASSWORD_DENIED',flush=True)
    time.sleep(5)
    call('xdotool','key','Escape' if mode=='lite' else 'ctrl+a')
    call('xdotool','type','--delay','80','--clearmodifiers','--file','-',input=password)
    call('xdotool','key','Return')
    wait_for(lambda:not locked(),'actual password-authenticated unlock',seconds=60)
    wait_for(ready,'selected desktop after native unlock',seconds=60)
    print('JR_OPTIONAL_AUTOLOGIN_REBOOT_LOCK_PASSED',mode,flush=True)
