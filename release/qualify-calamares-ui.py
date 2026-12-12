"""Disposable VM only: native administrator authentication and GUI cancellation.

This does not run partition jobs or qualify disk installation. The controller
never starts Calamares as root: the active user's manager starts stock pkexec.
"""
import ast,hashlib,json,subprocess,time
from pathlib import Path
from qemu_probe import run

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
def call(*args,input=None,check=True):
    result=run([*HELPER,*args],input_data=input,timeout=40)
    if check and result.returncode:raise RuntimeError(result.stderr[-2000:])
    return result
def widgets(flag):
    result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py',flag)
    if result.stderr:print('JR_CALAMARES_READ_ONLY_OBSERVER',result.stderr[-3000:],flush=True)
    return json.loads(result.stdout)
def activate(widget):
    call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--activate',input=json.dumps(widget))
def running():
    return subprocess.run(['pgrep','-x','calamares'],stdout=subprocess.DEVNULL).returncode==0
def failures():
    return subprocess.check_output(['journalctl','-b','--no-pager','-o','cat'],text=True).count('pam_unix(polkit-1:auth): authentication failure')
def wait(probe,label,seconds=180):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        result=probe()
        if result:return result
        time.sleep(2)
    raise RuntimeError('Timed out: '+label)

assert not running(),'An existing installer would invalidate this test'
assert subprocess.check_output(['systemd-detect-virt'],text=True).strip()=='qemu'
uid=call('id','-u').stdout.strip()
agent=call('pgrep','-u',uid,'-x','lxpolkit').stdout.strip()
password=Path('/root/jr-ci-password').read_text().strip()
assert password
before=failures()
# Qt activates its native accessibility bridge according to the session's
# supported org.a11y.Status preference. Enable that in the disposable human
# session before starting the actual app, like the existing GIS fixtures.
# Do not inject variables through pkexec or change its sanitization policy.
call('gsettings','set','org.gnome.desktop.interface','toolkit-accessibility','true')
call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--enable-accessibility')
# The packaged upstream hook advertises the existing accessibility bus to
# X11 clients without access to the user's session bus (including stock
# pkexec GUI apps). This is metadata on the already authorized display, not
# xhost permission changes, environment injection or an authentication bypass.
hook=Path('/etc/xdg/Xwayland-session.d/00-at-spi')
assert hook.is_file() and not hook.is_symlink(),'Missing native AT-SPI X11 advertisement hook'
owner=call('dpkg-query','-S',str(hook)).stdout.strip()
assert owner.startswith('at-spi2-core:'),'Unexpected accessibility hook owner'
before_property=call('xprop','-root','AT_SPI_BUS',check=False).stdout
call('/bin/sh',str(hook))
address=ast.literal_eval(call('gdbus','call','--session','--dest','org.a11y.Bus','--object-path','/org/a11y/bus',
    '--method','org.a11y.Bus.GetAddress').stdout)[0]
after_property=call('xprop','-root','AT_SPI_BUS').stdout
assert address.startswith('unix:') and address in after_property,'Native X11 accessibility bus advertisement differs'
print('JR_NATIVE_X11_ACCESSIBILITY_ADVERTISEMENT',json.dumps({'already_present':address in before_property,
    'matches_session_bus':True,'owner':owner,'hook_sha256':hashlib.sha256(hook.read_bytes()).hexdigest()}),flush=True)
# Qt 6.8 checks its session-bus connection before X11's AT_SPI_BUS fallback.
# The fixture adds Debian's standard autolaunch helper, never a user bus
# address/environment passed through pkexec or an alternate auth policy.
launcher=Path('/usr/bin/dbus-launch')
assert launcher.is_file() and not launcher.is_symlink(),'Missing standard D-Bus X11 helper'
assert call('dpkg-query','-S',str(launcher)).stdout.startswith('dbus-x11:')
print('JR_NATIVE_DBUS_X11_HELPER',hashlib.sha256(launcher.read_bytes()).hexdigest(),flush=True)
# A fresh user-manager service reflects an ordinary desktop launch. Merely
# forking pkexec beneath the root observer's no-new-privileges helper would
# instead test an unrelated inherited restriction. No policy is relaxed.
call('systemd-run','--user','--collect','--unit=jr-calamares-ui-test',
     '/usr/bin/pkexec','/usr/bin/calamares')
wrong=correct=acknowledged=False
end=time.monotonic()+240
while time.monotonic()<end:
    if running():
        assert wrong and acknowledged and correct and failures()>before,'Installer bypassed negative/positive native authentication'
        break
    if correct:
        state=call('systemctl','--user','show','jr-calamares-ui-test.service',
                   '--property=LoadState','--property=ActiveState','--property=Result',check=False).stdout
        if 'LoadState=not-found' in state or 'ActiveState=failed' in state:
            raise RuntimeError('Native Calamares exited before mapped UI; inspect its user journal')
    page=widgets('--auth-dialogs')
    if wrong and failures()>before and not acknowledged:
        errors=[w for w in page if 'Authentication failed!' in w['name'] and 'Wrong password?' in w['name']]
        if errors:
            error=max(errors,key=lambda w:len(w['trail']))
            dialogs=[w for w in page if w['role'] in ('dialog','alert','frame','window') and error['trail'][:len(w['trail'])]==w['trail']]
            if dialogs:
                dialog=max(dialogs,key=lambda w:len(w['trail']))
                buttons=[w for w in page if w['name']=='OK' and w['role'] in ('button','push button') and w['enabled'] and w['trail'][:len(dialog['trail'])]==dialog['trail']]
                if len(buttons)==1:activate(buttons[0]);acknowledged=True
        time.sleep(2);continue
    fields=[w for w in page if w['password'] and w['enabled']]
    if fields and (not wrong or acknowledged and not correct):
        call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--focus',input=json.dumps(fields[0]))
        call('xdotool','key','ctrl+a')
        call('xdotool','type','--clearmodifiers','--file','-',input=password if wrong else 'invalid-'+password)
        call('xdotool','key','Return')
        if wrong:correct=True
        else:wrong=True
    time.sleep(2)
else:raise RuntimeError('Native installer authorization failed')
assert call('pgrep','-u',uid,'-x','lxpolkit').stdout.strip()==agent,'Native authorization agent was replaced'
print('JR_CALAMARES_NATIVE_WRONG_DENIED_CORRECT_AUTHORIZED',flush=True)
try:
    page=wait(lambda:widgets('--installer'),'actual Calamares accessibility tree')
except RuntimeError:
    # Bounded read-only output from the exact native application scope.
    print(subprocess.run(['journalctl','-b','_SYSTEMD_USER_UNIT=jr-calamares-ui-test.service',
        '--no-pager','-n','120'],capture_output=True,text=True,timeout=15).stdout,flush=True)
    print(subprocess.run(['ps','-C','dbus-daemon','-o','pid,ppid,uid,args'],
        capture_output=True,text=True,timeout=10).stdout,flush=True)
    raise
print('JR_CALAMARES_NATIVE_VISIBLE_WIDGETS',json.dumps([(w['name'],w['role']) for w in page]),flush=True)
assert any('JR OS Lite' in w['name'] for w in page),'Wrong installer branding or startup failure'
cancel=[w for w in page if w['name'].replace('&','')=='Cancel' and w['role'] in ('button','push button') and w['enabled']]
assert len(cancel)==1,'No unique native cancellation control'
time.sleep(6)  # Preserve a genuine initial-page screenshot before interaction.
activate(cancel[0])
end=time.monotonic()+60
confirmed=False
while running() and time.monotonic()<end:
    page=widgets('--installer')
    if not confirmed and any('really want to cancel' in w['name'].lower() for w in page):
        yes=[w for w in page if w['name'].replace('&','')=='Yes' and w['role'] in ('button','push button') and w['enabled']]
        if len(yes)==1:activate(yes[0]);confirmed=True
    time.sleep(2)
assert not running(),'Installer did not close normally after native cancellation'
print('JR_CALAMARES_NATIVE_AUTH_CANCEL_PASSED',flush=True)
