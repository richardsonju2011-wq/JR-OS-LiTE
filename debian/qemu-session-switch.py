"""Disposable VM only: normal GDM password login and real JR mode transitions."""
import os
import sys
import json
from pathlib import Path
import subprocess
import time
from qemu_probe import run as run_probe

HELPER = ['python3', '-B', '/usr/bin/qemu-user-command.py']
uid = int(subprocess.check_output(['id', '-u', 'jr-test']))
home = Path('/home/jr-test')
boot = Path('/proc/sys/kernel/random/boot_id').read_text()

def call(*args, greeter=False, check=True, **kwargs):
    input_data=kwargs.pop('input',None)
    timeout=kwargs.pop('timeout',20)
    result = run_probe([*HELPER, *(['--greeter'] if greeter else []), *args],
                       timeout=timeout, input_data=input_data, **kwargs)
    if check and result.returncode:
        # Passwords are provided only over stdin, never command arguments.
        error = subprocess.CalledProcessError(result.returncode, args,
                                             output=result.stdout, stderr=result.stderr)
        error.add_note(f'Guest probe stdout: {result.stdout[-3000:]}\n'
                       f'Guest probe stderr: {result.stderr[-3000:]}')
        raise error
    return result

def wait_for(probe, description, seconds=150):
    end = time.monotonic() + seconds
    last_error = None
    while time.monotonic() < end:
        try:
            if probe():
                return
        except (subprocess.SubprocessError, OSError) as error:
            last_error = error
        time.sleep(2)
    raise RuntimeError('Timed out: ' + description) from last_error

def process(name):
    return subprocess.run(['pgrep', '-u', str(uid), '-x', name], capture_output=True).returncode == 0

_reported_started = set()

def gnome_startup_complete():
    result = subprocess.run(['pgrep','-u',str(uid),'-x','gnome-shell'],
                            capture_output=True,text=True,check=False,timeout=10)
    pids = result.stdout.split()
    if result.returncode or len(pids)!=1 or not pids[0].isdigit(): return False
    pid=pids[0]
    fields=Path('/proc',pid,'stat').read_text().rsplit(')',1)[1].split()
    start_us=int(fields[19])*1000000//os.sysconf('SC_CLK_TCK')
    message_id='f3ea493c22934e26811cd62abe8e203a'
    result=subprocess.run(['journalctl','-b','_PID='+pid,'_UID='+str(uid),
                           'MESSAGE_ID='+message_id,'--no-pager','-n','1','-o','json'],
                          capture_output=True,text=True,check=True,timeout=10)
    records=[json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    matched=any(record.get('_PID')==pid and record.get('_UID')==str(uid)
                and record.get('MESSAGE_ID')==message_id
                and int(record.get('__MONOTONIC_TIMESTAMP','-1'))>=start_us
                for record in records)
    if matched and pid not in _reported_started:
        print('JR_GNOME_CURRENT_PID_LAYOUT_STARTUP_COMPLETE',pid,
              'uid='+str(uid),'start_us='+str(start_us),flush=True)
        _reported_started.add(pid)
    return matched

def ready(mode):
    if mode == 'lite':
        return process('openbox') and not process('gnome-shell') and 'JR OS Lite Desktop' in call('xwininfo', '-root', '-tree').stdout
    return gnome_startup_complete() and process('gnome-shell') and not process('openbox') and 'true' in call(
        'gdbus', 'call', '--session', '--dest', 'org.gnome.SessionManager',
        '--object-path', '/org/gnome/SessionManager', '--method',
        'org.gnome.SessionManager.IsSessionRunning').stdout

# Read-only probe for the common candidate-kernel observer. Exit before any
# shared-file write, mode preference, logout, login or locking action below.
if sys.argv[1:] == ['--probe-gnome-ready']:
    raise SystemExit(0 if ready('gnome') else 1)

initial = Path('/etc/jr-test-mode').read_text().strip()
sentinel = home/'Documents/jr-mode-shared.txt'
sentinel.parent.mkdir(exist_ok=True)
sentinel.write_text('Shared user data across actual GDM sessions\n')
os.chown(sentinel.parent, uid, uid)
os.chown(sentinel, uid, uid)
for mode in [('gnome' if initial == 'lite' else 'lite'), initial]*2:
    transition_started = time.monotonic()
    call('python3', '-c', "import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from desktop_mode import remember;remember('"+mode+"')")
    # Use the official selector on re-login. Only the isolated AccountsService
    # test account changes; authentication and PAM remain the real GDM stack.
    for method,value in [('SetSession','jr-os-lite'),('SetSessionType','x11')]:
        subprocess.run(['gdbus','call','--system','--dest','org.freedesktop.Accounts',
            '--object-path',f'/org/freedesktop/Accounts/User{uid}','--method',
            'org.freedesktop.Accounts.User.'+method,value],check=True,capture_output=True)
    current=subprocess.check_output(['gdbus','call','--system','--dest','org.freedesktop.Accounts',
        '--object-path',f'/org/freedesktop/Accounts/User{uid}','--method',
        'org.freedesktop.DBus.Properties.Get','org.freedesktop.Accounts.User','Session'],text=True)
    assert 'jr-os-lite' in current,'GDM primary saved Session was not updated'
    previous = 'lite' if mode == 'gnome' else 'gnome'
    if previous=='gnome':
        # Read-only identification of the actual ClientN mentioned by a stuck
        # GNOME logout. No client is unregistered or forcibly terminated.
        try:
            clients=call('python3','-c', '''
import json,gi
from gi.repository import Gio,GLib
bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
def query(path,interface,method):
    return bus.call_sync('org.gnome.SessionManager',path,interface,method,None,None,Gio.DBusCallFlags.NONE,1000,None).unpack()[0]
paths=query('/org/gnome/SessionManager','org.gnome.SessionManager','GetClients')
records=[]
for path in paths[:32]:
    try:records.append({'path':path,'app_id':query(path,'org.gnome.SessionManager.Client','GetAppId')})
    except GLib.Error as error:records.append({'path':path,'error':str(error)})
print(json.dumps(records))
''',timeout=60)
            print('JR_LOGOUT_REGISTERED_CLIENTS',clients.stdout.strip(),flush=True)
        except (OSError,subprocess.SubprocessError) as error:
            print('JR_LOGOUT_CLIENT_SNAPSHOT_UNAVAILABLE',type(error).__name__,flush=True)
    call(*(['gnome-session-quit', '--logout', '--no-prompt'] if previous == 'gnome' else ['openbox', '--exit']))
    wait_for(lambda: not process('openbox') and not process('gnome-shell'), 'previous desktop exit')
    wait_for(lambda: call('xdotool', 'getdisplaygeometry', greeter=True).returncode == 0, 'real GDM greeter')
    wait_for(lambda: 'GNOME Shell' in call('wmctrl', '-m', greeter=True).stdout,
             'GDM compositor window-manager readiness')
    # GDM deliberately locks this key in its system dconf profile. The old
    # probe failed by writing an administrator-owned greeter preference. The
    # disposable fixture now configures accessibility before boot. Verify that
    # effective profile without a runtime write or authentication-policy change.
    accessibility = call('gsettings', 'get', 'org.gnome.desktop.interface',
                         'toolkit-accessibility', greeter=True).stdout.strip()
    writable = call('gsettings', 'writable', 'org.gnome.desktop.interface',
                    'toolkit-accessibility', greeter=True).stdout.strip()
    print('JR_GDM_ACCESSIBILITY_POLICY', accessibility, 'writable='+writable, flush=True)
    print('JR_GREETER_PROBE_CONTEXT',call('--describe',greeter=True).stdout.strip(),flush=True)
    assert accessibility == 'true', 'GDM accessibility is not enabled in its effective system profile'
    widgets = {}
    reported = set()
    def widget(kind):
        result = call('python3', '-B', '/usr/bin/qemu-gdm-widget.py', kind, greeter=True, check=False, timeout=60)
        if result.returncode:
            reason = (result.returncode,(result.stderr+result.stdout)[:1800])
            if reason not in reported:
                print('JR_GREETER_WIDGET_PROBE',kind,*reason,flush=True)
                reported.add(reason)
            return False
        widgets[kind] = json.loads(result.stdout)
        return True
    wait_for(lambda: widget('user'), 'visible GDM username widget')
    point = widgets['user']
    call('xdotool', 'mousemove', str(point['x']), str(point['y']), 'click', '1', greeter=True)
    wait_for(lambda: widget('password'), 'visible GDM password widget')
    password = Path('/root/jr-ci-password').read_text().strip()
    call('xdotool', 'type', '--clearmodifiers', '--file', '-', greeter=True, input=password)
    call('xdotool', 'key', 'Return', greeter=True)
    def accept_remembered():
        result = call('xdotool', 'search', '--name', '^JR desktop mode$', check=False)
        if result.returncode:
            return False
        window = result.stdout.splitlines()[0]
        call('xdotool', 'windowfocus', '--sync', window, 'key', 'Return')
        return True
    wait_for(accept_remembered, 'official remembered-mode selector')
    wait_for(lambda: ready(mode), 'selected '+mode+' desktop')
    started = json.loads(Path(f'/run/user/{uid}/jr-desktop-start.json').read_text())
    print('JR_SWITCH_STARTUP_SECONDS', json.dumps({'mode': mode,
          'session_launch_to_readiness': time.monotonic()-started['monotonic'],
          'whole_transition_including_greeter_authentication': time.monotonic()-transition_started}), flush=True)
    assert Path('/proc/sys/kernel/random/boot_id').read_text() == boot, 'Unexpected reboot'
    assert sentinel.read_text() == 'Shared user data across actual GDM sessions\n'
    assert call('python3', '-c', "import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from desktop_mode import selected;print(selected())").stdout.strip() == mode
    if mode == 'lite':
        leftovers = subprocess.run(['pgrep', '-u', str(uid), '-f', 'gnome-session-binary|/gsd-|localsearch'], capture_output=True, text=True)
        assert leftovers.returncode != 0, 'GNOME services remain in Lite: '+leftovers.stdout
    else:
        assert not process('xss-lock'), 'Lite lock agent remains in GNOME'
    print('JR_ACTUAL_SESSION_SWITCH', previous, 'to', mode, 'same boot/home; remembered selector; exclusive WM', flush=True)
    time.sleep(15)
    subprocess.run(['python3', '-B', '/usr/bin/measure-session.py'], check=True, timeout=45)
if initial == 'lite':
    assert process('xss-lock'), 'Lite session has no logind lock agent'
    call('sh','-c','test -n "$XDG_SESSION_ID" && loginctl lock-session "$XDG_SESSION_ID"')
    wait_for(lambda: process('i3lock'), 'Lite PAM lock screen', seconds=30)
    call('xdotool','key','Escape')
    time.sleep(2)
    assert process('i3lock'), 'Escape removed Lite lock'
    call('xdotool','type','--clearmodifiers','--file','-',input='invalid-'+password)
    call('xdotool','key','Return')
    time.sleep(4)
    assert process('i3lock'), 'Wrong password removed Lite lock'
    print('JR_LITE_LOCK_ESCAPE_AND_WRONG_PASSWORD_DENIED',flush=True)
    call('xdotool','key','Escape')
    call('xdotool','type','--clearmodifiers','--file','-',input=password)
    call('xdotool','key','Return')
    wait_for(lambda: not process('i3lock'), 'authenticated Lite unlock', seconds=30)
    assert ready('lite'), 'Lite desktop not ready after unlock'
    print('JR_LITE_LOCK_CORRECT_PASSWORD_ACCEPTED',flush=True)
if initial == 'gnome':
    assert call('gsettings','get','org.gnome.desktop.lockdown','disable-lock-screen').stdout.strip()=='false', 'Human GNOME session disables locking'
    # Enable only the disposable human user's accessibility bridge for widget
    # inspection. Authentication and lock policy remain unchanged.
    call('gsettings','set','org.gnome.desktop.interface','toolkit-accessibility','true')
    call('gdbus', 'call', '--timeout','50', '--session', '--dest', 'org.gnome.ScreenSaver',
         '--object-path', '/org/gnome/ScreenSaver', '--method', 'org.gnome.ScreenSaver.Lock',timeout=60)
    def locked():
        return 'true' in call('gdbus', 'call', '--timeout','50', '--session', '--dest', 'org.gnome.ScreenSaver',
                             '--object-path', '/org/gnome/ScreenSaver', '--method',
                             'org.gnome.ScreenSaver.GetActive',timeout=60).stdout
    wait_for(locked, 'GNOME authenticated lock screen', seconds=30)
    call('xdotool', 'key', 'Escape')
    time.sleep(3)
    assert locked(), 'Unauthenticated Escape unlocked session'
    print('JR_GNOME_LOCK_ACTIVE_UNAUTHENTICATED_ESCAPE_DENIED', flush=True)
    call('xdotool','key','Return')
    # Normal keyboard interaction, not AT-SPI traversal of the protected shell.
    # The latter intermittently stalls in llvmpipe/TCG. Require an actual PAM
    # rejection below, then an actual authenticated lock-state transition.
    time.sleep(5)
    def pam_rejections():
        text=subprocess.check_output(['journalctl','-b','--no-pager','-o','cat'],text=True)
        return text.count('pam_unix(gdm-password:auth): authentication failure')
    rejected_before=pam_rejections()
    # Both password values travel through stdin only, never logs or argv.
    call('xdotool', 'type', '--delay','80','--clearmodifiers', '--file', '-', input='invalid-'+password)
    call('xdotool', 'key', 'Return')
    wait_for(lambda:pam_rejections()>rejected_before,'actual PAM wrong-password rejection',seconds=40)
    assert locked(), 'Incorrect password unlocked the session'
    print('JR_GNOME_LOCK_WRONG_PASSWORD_DENIED', flush=True)
    time.sleep(5)  # allow the native authentication-failure delay to finish
    call('xdotool', 'key', 'ctrl+a')
    call('xdotool', 'type', '--delay','80','--clearmodifiers', '--file', '-', input=password)
    call('xdotool', 'key', 'Return')
    wait_for(lambda: not locked(), 'authenticated GNOME unlock', seconds=30)
    assert ready('gnome'), 'Desktop not ready after authenticated unlock'
    print('JR_GNOME_LOCK_CORRECT_PASSWORD_ACCEPTED', flush=True)
print('JR_SESSION_SWITCHES_PASSED', flush=True)
