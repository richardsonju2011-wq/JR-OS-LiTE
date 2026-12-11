"""Real GNOME Software GUI transactions as a disposable, passworded VM user.

Root orchestration only reads package state. Installation/removal must happen
through the normal user's actual store window and its unchanged Polkit policy.
"""
import json
import os
from pathlib import Path
import subprocess
import time
from qemu_probe import run as run_probe

HELPER=['python3','-B','/usr/bin/qemu-user-command.py']
APP_HELPER=[*HELPER,'--user-scope']
PACKAGE='gnome-calculator'
APPLICATION='org.gnome.Calculator.desktop'
SEARCH_QUERY='GNOME Calculator'
def call(*args,check=True,**kwargs):
    result=run_probe([*HELPER,*args],timeout=kwargs.pop('timeout',30),input_data=kwargs.pop('input',None),**kwargs)
    if check and result.returncode:raise RuntimeError(result.stderr[-2000:])
    return result
def installed():
    result=subprocess.run(['dpkg-query','-W','-f=${db:Status-Status}',PACKAGE],capture_output=True,text=True)
    return result.returncode==0 and result.stdout=='installed'
def critical():
    return subprocess.check_output(['dpkg-query','-W','-f=${binary:Package} ${Version}\n',
        'systemd','libsystemd-shared','libsystemd0','udev','libudev1'],text=True)
def store_resources():
    owner=int(call('id','-u').stdout);records=[]
    for directory in Path('/proc').glob('[0-9]*'):
        try:
            status=dict(line.split(':',1) for line in (directory/'status').read_text().splitlines())
            if int(status['Uid'].split()[0])!=owner:continue
            name=status['Name'].strip();args=(directory/'cmdline').read_bytes().split(b'\0')
            if not (name=='gnome-software' or any(a.endswith(b'/app_center.py') for a in args)
                    or (name=='xprop' and b'-spy' in args)):continue
            fields=(directory/'stat').read_text().rsplit(')',1)[1].split()
            records.append({'pid':int(directory.name),'name':name,
                'rss_kib':int(status.get('VmRSS','0 kB').split()[0]),
                'cpu_seconds':(int(fields[11])+int(fields[12]))/os.sysconf('SC_CLK_TCK')})
        except (OSError,KeyError,ValueError):continue
    return {'monotonic':time.monotonic(),'processes':records,
            'rss_kib_sum':sum(r['rss_kib'] for r in records),
            'cpu_seconds':sum(r['cpu_seconds'] for r in records)}
def widgets(controls=False,passwords=False,find_name=None):
    ensure_unlocked()
    try:
        result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py',
                    *(['--passwords'] if passwords else ['--store-find='+find_name] if find_name is not None else ['--store-controls'] if controls else ['--store']),check=False,timeout=60)
    except subprocess.TimeoutExpired:
        # The caller's overall deadline still applies, and run_probe has
        # already terminated this timed-out probe's descendants.
        print('JR_ACCESSIBILITY_PROBE_RETRY_AFTER_TIMEOUT',flush=True)
        return []
    if result.stderr:print('JR_NATIVE_WIDGET_PROBE_DIAGNOSTIC',result.stderr[-4000:],flush=True)
    return json.loads(result.stdout) if result.returncode==0 else []
def click(widget):
    call('python3','-B','/usr/bin/qemu-accessible-widgets.py',
         '--activate' if widget['role'] in ('button','push button') else '--focus',
         input=json.dumps(widget))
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
bridge=call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--enable-accessibility')
print('JR_STORE_NATIVE_ACCESSIBILITY_BRIDGE',bridge.stderr,flush=True)
log=Path('/tmp/jr-app-center-test.log').open('w')
password=Path('/root/jr-ci-password').read_text().strip()

def lite_locked():
    return call('pgrep','-u',call('id','-u').stdout.strip(),'-x','i3lock',check=False).returncode==0

def ensure_unlocked():
    # Long real dependency transactions can outlast the normal idle timeout.
    # An accessible Polkit entry beneath i3lock is not a usable input target.
    # Authenticate normally; never kill the locker or change its policy.
    if not lite_locked():return
    call('xdotool','key','Escape')
    call('xdotool','type','--delay','80','--clearmodifiers','--file','-',input=password)
    call('xdotool','key','Return')
    wait_for(lambda:not lite_locked(),'password-authenticated idle lock recovery',seconds=45)
    # Wake display power for actual captures, without changing timeout policy.
    call('xset','dpms','force','on',check=False)
    assert 'JR OS Lite Desktop' in call('xwininfo','-root','-tree').stdout
    print('JR_APP_CENTER_IDLE_LOCK_PASSWORD_ACCEPTED',flush=True)
def native_task(script,label,*arguments):
    path=Path('/tmp/jr-'+label+'.log')
    with path.open('w') as output:
        task=subprocess.Popen([*APP_HELPER,'python3','-B','/usr/bin/'+script,*arguments],
                              stdout=output,stderr=output)
        authorizations=0;deadline=time.monotonic()+240
        try:
            while task.poll() is None and time.monotonic()<deadline:
                fields=[w for w in widgets(passwords=True) if w['password'] and w['enabled']]
                if fields:
                    click(fields[0]);call('xdotool','key','ctrl+a')
                    call('xdotool','type','--clearmodifiers','--file','-',input=password)
                    call('xdotool','key','Return');authorizations+=1
                    assert authorizations<=3,'Native '+label+' authorization did not succeed'
                    print('JR_NATIVE_AUTHORIZATION_DIALOG',label,flush=True)
                time.sleep(2)
            assert task.poll()==0,'Actual '+label+' did not finish'
        finally:
            output.flush()
            print('JR_NATIVE_TASK_LOG',label,path.read_text()[-16000:],flush=True)
# Qualify JR preferences on an existing passworded administrator independently
# of the separate native first-account bootstrap. This cannot qualify creation.
native_task('qemu-setup-ui.py','existing-account-setup')
print('JR_EXISTING_ACCOUNT_SETUP_REAL_BACKEND_PASSED_NOT_ACCOUNT_CREATION',flush=True)
native_task('qemu-refresh-ui.py','catalog-cancel-retry')
launch=subprocess.Popen([*APP_HELPER,'env','GSK_RENDERER=cairo','python3','-s','-E','-B',
    '/usr/share/jr-os-lite/app_center.py'],stdout=log,stderr=log)
closed_cleanly=False
try:
    initial_authorizations=0
    def initial_store_window():
        global initial_authorizations
        page=widgets(passwords=True)
        secrets=[w for w in page if w['password'] and w['enabled']]
        if secrets:
            click(secrets[0]);call('xdotool','key','ctrl+a')
            call('xdotool','type','--clearmodifiers','--file','-',input=password)
            call('xdotool','key','Return');initial_authorizations+=1
            assert initial_authorizations<=3,'Catalog authorization did not succeed'
            print('JR_APP_CENTER_NATIVE_CATALOG_AUTHORIZATION_DIALOG',flush=True)
            time.sleep(4)
        result=call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from app_center_lifecycle import store_windows;print('\\n'.join(store_windows()))")
        # An X11 window can map before GTK registers a usable AT-SPI tree.
        # Require actual visible native controls within the same startup bound
        # before beginning a package-details or transaction assertion.
        return bool(result.stdout.strip()) and bool(widgets(controls=True))
    wait_for(initial_store_window,'actual App Center window after native catalog refresh',seconds=240)
    print('JR_APP_CENTER_NATIVE_WINDOW_VISIBLE',flush=True)
    search_started=time.monotonic()
    # Keep the expensive broad-query failures in the qualification record.
    # This precise human query independently qualifies a real visible search
    # and native transactions; it does not prove broad-search performance.
    print('JR_APP_CENTER_SEARCH_QUERY',SEARCH_QUERY,flush=True)
    call('gnome-software','--search='+SEARCH_QUERY)
    wait_for(lambda:any(w['name']=='Calculator' for w in widgets(find_name='Calculator')),'real application search result',seconds=360)
    print('JR_APP_CENTER_SEARCH_PASSED','seconds='+str(time.monotonic()-search_started),flush=True)
    # Navigate the real existing window using the documented upstream CLI.
    # This does not execute a package transaction or bypass authorization.
    # The package-only route creates a fresh anonymous GsApp in upstream
    # details_pkg_activated(). Follow the real catalog identity instead so
    # install state and its normal Uninstall action share the same object.
    call('gnome-software','--details='+APPLICATION)
    def transaction(removing):
        clicked=False;authorizations=0;previous=None;end=time.monotonic()+240
        clicked_at=0;confirmation_checked=False;first_action_trail=None
        while time.monotonic()<end:
            if installed()!=removing:
                # dpkg may report installed before PackageKit has finished
                # configuring dependencies. Never navigate away on that alone.
                idle=call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from app_center_lifecycle import packagekit_idle;print(packagekit_idle())")
                if idle.stdout.strip()!='True':
                    time.sleep(2);continue
                print('JR_APP_CENTER_TRANSACTION_PASSED',
                      'remove' if removing else 'install','password_dialogs='+str(authorizations),flush=True)
                return
            secrets=[w for w in widgets(passwords=True) if w['password'] and w['enabled']]
            if secrets:
                click(secrets[0]);call('xdotool','key','ctrl+a')
                call('xdotool','type','--clearmodifiers','--file','-',input=password)
                call('xdotool','key','Return');authorizations+=1
                assert authorizations<=3,'Repeated authorization failure'
                time.sleep(4);continue
            if clicked and (not removing or confirmation_checked or time.monotonic()-clicked_at<10):
                time.sleep(2);continue
            page=widgets(controls=True)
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
            buttons=[w for w in page if w['role'] in ('push button','button') and w['enabled']]
            choices=[w for w in buttons if
                (w['name'].replace('_','').strip().lower().startswith('uninstall') if removing else
                 w['name'].replace('_','').strip().lower()=='install')]
            if clicked:
                choices=[w for w in choices if w['trail']!=first_action_trail]
            if choices:
                # Confirmation dialogs normally follow the main details page.
                # Prefer the lower dialog action when two matching buttons show.
                chosen=sorted(choices,key=lambda w:w['y'])[-1]
                click(chosen)
                if not clicked:
                    first_action_trail=chosen['trail']
                    # Catalog refinement and native authorization precede the
                    # real dependency transaction. Give that operation its own
                    # finite budget instead of cancelling a progressing install
                    # when the earlier details-page wait consumed most of it.
                    end=time.monotonic()+900
                if clicked:confirmation_checked=True
                clicked=True;clicked_at=time.monotonic();time.sleep(3)
            elif not clicked:time.sleep(2)
            else:time.sleep(2)
        raise RuntimeError('Store transaction did not complete through its real UI')
    transaction(False)
    # Native app launch proves more than a changed package status.
    app=subprocess.Popen([*HELPER,'env','GSK_RENDERER=cairo','gnome-calculator'],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    wait_for(lambda:'Calculator' in call('xwininfo','-root','-tree').stdout,'installed calculator window',seconds=45)
    call('xdotool','search','--class','gnome-calculator','windowclose',check=False)
    # Regress the observed removal failure: native accessibility can still
    # expose the authorization dialog underneath an authenticated lock.
    context=json.loads(call('--describe').stdout)
    session=context['environment']['XDG_SESSION_ID']
    call('loginctl','lock-session',session)
    wait_for(lite_locked,'actual lock before removal')
    call('xdotool','key','Escape')
    call('xdotool','type','--delay','80','--clearmodifiers','--file','-',input='invalid-'+password)
    call('xdotool','key','Return');time.sleep(5)
    assert lite_locked(),'Incorrect password removed the native lock'
    print('JR_APP_CENTER_IDLE_LOCK_WRONG_PASSWORD_DENIED',flush=True)
    ensure_unlocked()
    call('gnome-software','--details='+APPLICATION)
    transaction(True)
    assert critical()==before,'App transaction changed protected core package versions'
    call('python3','-B','/usr/share/jr-os-lite/package_policy.py')
    call('gnome-software','--mode=updates')
    # Mapping a loading page does not guarantee its accessibility tree is
    # ready. Observe the same native UI assertion within the existing generic
    # readiness bound instead of assuming it completes after five seconds.
    wait_for(lambda:any('update' in w['name'].lower() for w in widgets()),
             'Manual updates interface missing')
    print('JR_APP_CENTER_MANUAL_UPDATES_UI_VISIBLE_NOT_A_COMPLETED_UPDATE',flush=True)
    first=store_resources();time.sleep(5);second=store_resources()
    print('JR_APP_CENTER_MEASUREMENTS',json.dumps({'scope':'native Software plus JR supervisor and its X11 observer; excludes PackageKit system daemon and desktop',
        'samples':[first,second],'cpu_percent_one_core':100*(second['cpu_seconds']-first['cpu_seconds'])/(second['monotonic']-first['monotonic'])}),flush=True)
    windows=call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from app_center_lifecycle import store_windows;print('\\n'.join(store_windows()))").stdout.splitlines()
    assert windows,'No actual store window to close'
    for identity in windows:call('xdotool','windowactivate','--sync',identity,'key','alt+F4')
    wait_for(lambda: launch.poll() is not None,'App Center lifecycle supervisor exit',seconds=60)
    assert launch.returncode==0,'App Center supervisor failed'
    uid=call('id','-u').stdout.strip()
    wait_for(lambda:call('pgrep','-u',uid,'-x','gnome-software',check=False).returncode==1,
             'no resident Software process after ordinary window close',seconds=30)
    closed_cleanly=True
    stopped=store_resources();assert not stopped['processes'],'Store/supervisor/observer still resident'
    print('JR_APP_CENTER_STOPPED_MEASUREMENTS',json.dumps(stopped),flush=True)
    wait_for(lambda:subprocess.run(['pgrep','-x','packagekitd'],capture_output=True).returncode==1,
             'native PackageKit idle shutdown with no active transactions',seconds=45)
    print('JR_PACKAGEKIT_NATIVE_IDLE_SHUTDOWN_PASSED',flush=True)
    native_task('qemu-refresh-ui.py','manual-metadata-refresh','--no-cancel')
    assert critical()==before and not installed(),'Manual metadata refresh installed or changed protected packages'
    print('JR_MANUAL_METADATA_REFRESH_COMPLETED_NO_PACKAGE_INSTALLATION',flush=True)
    print('JR_APP_CENTER_WINDOW_CLOSE_NO_RESIDENT_STORE_PASSED',flush=True)
    print('JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED',flush=True)
finally:
    if not closed_cleanly:
        # Read-only second traversal on failure only; never activate a widget,
        # retry the failed transaction, or turn this fatal result into a pass.
        try:
            diagnostic=call('python3','-B','/usr/bin/qemu-accessible-widgets.py',
                            '--store-diagnostic',check=False,timeout=60)
            print('JR_STORE_FAILURE_ACCESSIBILITY_DIAGNOSTIC',diagnostic.stdout[-20000:],diagnostic.stderr[-2000:],flush=True)
        except (subprocess.TimeoutExpired,RuntimeError) as error:
            print('JR_STORE_FAILURE_DIAGNOSTIC_UNAVAILABLE',type(error).__name__,flush=True)
    # Official graceful Quit, never kill a package manager mid-transaction.
    if not closed_cleanly:
        try:
            idle=call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from app_center_lifecycle import packagekit_idle;print(packagekit_idle())",check=False)
            if idle.returncode==0 and idle.stdout.strip()=='True':
                call('gnome-software','--quit',check=False)
            else:print('JR_TEST_STORE_NOT_QUIT_ACTIVE_OR_UNKNOWN_TRANSACTION',flush=True)
        except (RuntimeError,subprocess.TimeoutExpired) as error:
            # Unknown is never safe to Quit. Retain the primary exception and
            # publish native logs even when this read-only cleanup probe fails.
            print('JR_TEST_STORE_NOT_QUIT_CLEANUP_UNAVAILABLE',type(error).__name__,flush=True)
    try:launch.wait(timeout=20)
    except subprocess.TimeoutExpired:pass
    log.close()
    print('JR_APP_CENTER_NATIVE_LOG',Path('/tmp/jr-app-center-test.log').read_text()[-16000:],flush=True)
    subprocess.run(['journalctl','-b','-u','polkit','-u','packagekit','--no-pager'],check=False)
