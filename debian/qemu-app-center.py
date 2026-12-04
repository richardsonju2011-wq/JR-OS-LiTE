"""Real GNOME Software GUI transactions as a disposable, passworded VM user.

Root orchestration only reads package state. Installation/removal must happen
through the normal user's actual store window and its unchanged Polkit policy.
"""
import json
from pathlib import Path
import subprocess
import time

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
PACKAGE='gnome-calculator'
def call(*args,check=True,**kwargs):
    result=subprocess.run([*HELPER,*args],text=True,capture_output=True,timeout=30,check=False,**kwargs)
    if check and result.returncode:raise RuntimeError(result.stderr[-2000:])
    return result
def installed():
    result=subprocess.run(['dpkg-query','-W','-f=${db:Status-Status}',PACKAGE],capture_output=True,text=True)
    return result.returncode==0 and result.stdout=='installed'
def critical():
    return subprocess.check_output(['dpkg-query','-W','-f=${binary:Package} ${Version}\n',
        'systemd','libsystemd-shared','libsystemd0','udev','libudev1'],text=True)
def widgets():
    result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py',check=False)
    return json.loads(result.stdout) if result.returncode==0 else []
def click(widget):
    call('xdotool','mousemove',str(widget['x']),str(widget['y']),'click','1')
def wait_for(probe,label,seconds=180):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if probe():return
        time.sleep(2)
    raise RuntimeError('Timed out: '+label)

before=critical()
assert not installed(),'Choose a disposable app absent from the base image'
call('python3','-B','/usr/share/jr-os-lite/package_policy.py')
assert call('gsettings','get','org.gnome.software','download-updates').stdout.strip()=='false'
call('gsettings','set','org.gnome.desktop.interface','toolkit-accessibility','true')
log=Path('/tmp/jr-app-center-test.log').open('w')
launch=subprocess.Popen([*HELPER,'env','GSK_RENDERER=cairo','python3','-s','-E','-B',
    '/usr/share/jr-os-lite/app_center.py'],stdout=log,stderr=log)
closed_cleanly=False
try:
    wait_for(lambda: any('software' in w['name'].lower() for w in widgets()),'actual App Center window')
    print('JR_APP_CENTER_NATIVE_WINDOW_VISIBLE',flush=True)
    call('gnome-software','--search=Calculator')
    wait_for(lambda:any(w['name']=='Calculator' for w in widgets()),'real application search result')
    print('JR_APP_CENTER_SEARCH_PASSED',flush=True)
    # Navigate the real existing window using the documented upstream CLI.
    # This does not execute a package transaction or bypass authorization.
    call('gnome-software','--details-pkg='+PACKAGE)
    password=Path('/root/jr-ci-password').read_text().strip()
    def transaction(removing):
        clicked=False;authorizations=0;previous=None;end=time.monotonic()+240
        while time.monotonic()<end:
            if installed()!=removing:
                print('JR_APP_CENTER_TRANSACTION_PASSED',
                      'remove' if removing else 'install','password_dialogs='+str(authorizations),flush=True)
                return
            page=widgets()
            labels=[(w['name'],w['role']) for w in page if w['name']][:60]
            if labels!=previous:
                print('JR_APP_CENTER_ACTUAL_WIDGETS',json.dumps(labels),flush=True);previous=labels
            secrets=[w for w in page if w['password'] and w['enabled']]
            if secrets:
                click(secrets[0]);call('xdotool','key','ctrl+a')
                call('xdotool','type','--clearmodifiers','--file','-',input=password)
                call('xdotool','key','Return');authorizations+=1
                assert authorizations<=3,'Repeated authorization failure'
                time.sleep(4);continue
            buttons=[w for w in page if w['role']=='push button' and w['enabled']]
            choices=[w for w in buttons if
                (w['name'].replace('_','').strip().lower().startswith('uninstall') if removing else
                 w['name'].replace('_','').strip().lower()=='install')]
            if choices:
                # Confirmation dialogs normally follow the main details page.
                # Prefer the lower dialog action when two matching buttons show.
                click(sorted(choices,key=lambda w:w['y'])[-1]);clicked=True;time.sleep(3)
            elif not clicked:time.sleep(2)
            else:time.sleep(2)
        raise RuntimeError('Store transaction did not complete through its real UI')
    transaction(False)
    # Native app launch proves more than a changed package status.
    app=subprocess.Popen([*HELPER,'env','GSK_RENDERER=cairo','gnome-calculator'],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    wait_for(lambda:'Calculator' in call('xwininfo','-root','-tree').stdout,'installed calculator window',seconds=45)
    call('xdotool','search','--class','gnome-calculator','windowclose',check=False)
    call('gnome-software','--details-pkg='+PACKAGE)
    transaction(True)
    assert critical()==before,'App transaction changed protected core package versions'
    call('python3','-B','/usr/share/jr-os-lite/package_policy.py')
    call('gnome-software','--mode=updates')
    time.sleep(5)
    assert any('update' in w['name'].lower() for w in widgets()),'Manual updates interface missing'
    print('JR_APP_CENTER_MANUAL_UPDATES_UI_VISIBLE_NOT_A_COMPLETED_UPDATE',flush=True)
    windows=call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from app_center_lifecycle import store_windows;print('\\n'.join(store_windows()))").stdout.splitlines()
    assert windows,'No actual store window to close'
    for identity in windows:call('xdotool','windowactivate','--sync',identity,'key','alt+F4')
    wait_for(lambda: launch.poll() is not None,'App Center lifecycle supervisor exit',seconds=60)
    assert launch.returncode==0,'App Center supervisor failed'
    uid=call('id','-u').stdout.strip()
    wait_for(lambda:call('pgrep','-u',uid,'-x','gnome-software',check=False).returncode==1,
             'no resident Software process after ordinary window close',seconds=30)
    closed_cleanly=True
    print('JR_APP_CENTER_WINDOW_CLOSE_NO_RESIDENT_STORE_PASSED',flush=True)
    print('JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED',flush=True)
finally:
    # Official graceful Quit, never kill a package manager mid-transaction.
    if not closed_cleanly:call('gnome-software','--quit',check=False)
    try:launch.wait(timeout=20)
    except subprocess.TimeoutExpired:pass
    log.close()
    print('JR_APP_CENTER_NATIVE_LOG',Path('/tmp/jr-app-center-test.log').read_text()[-16000:],flush=True)
