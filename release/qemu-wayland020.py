"""Native password login and genuine Wayland protocol/UI checks in QEMU only."""
import configparser,json,pwd,stat,subprocess,time,traceback
from pathlib import Path

if subprocess.check_output(['systemd-detect-virt'],text=True).strip()!='qemu' or not Path('/etc/jr-test-wayland').is_file():
    raise PermissionError('Private QEMU Wayland fixture required')

def call(*args,greeter=False,check=True,input=None,timeout=20):
    r=subprocess.run(['python3','-B','/usr/bin/qemu-user-command.py',
        *(['--greeter'] if greeter else []),*args],input=input,text=True,capture_output=True,timeout=timeout)
    if check and r.returncode:raise RuntimeError('Native probe failed: '+args[0]+' '+r.stderr[-1200:])
    return r

def wait(probe,label,seconds=150):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        try:
            result=probe()
            if result:return result
        except (OSError,subprocess.SubprocessError):pass
        time.sleep(2)
    raise RuntimeError('Timed out: '+label)

keyboard=None
try:
    from qemu_keyboard020 import Keyboard
    keyboard=Keyboard()
    wait(lambda:subprocess.run(['systemctl','is-active','--quiet','graphical.target']).returncode==0,'system graphical target without observer blockage')
    uid=pwd.getpwnam('jr-test').pw_uid
    config=configparser.ConfigParser();config.read('/etc/gdm3/daemon.conf')
    assert not config.getboolean('daemon','AutomaticLoginEnable',fallback=False)
    assert config.get('daemon','WaylandEnable',fallback='true').lower()!='false'
    password=Path('/root/jr-ci-password').read_text().strip()
    widget_errors=set()
    def widget(kind,greeter=True):
        r=call('python3','-B','/usr/bin/qemu-gdm-widget.py',kind,'jr-test',greeter=greeter,check=False,timeout=60)
        if r.returncode:
            detail=(kind,greeter,r.returncode,(r.stderr+r.stdout)[-1800:])
            if detail not in widget_errors and len(widget_errors)<12:
                print('JR_WAYLAND_WIDGET_OBSERVER_FAILURE',json.dumps(detail),flush=True)
                widget_errors.add(detail)
        return json.loads(r.stdout) if r.returncode==0 else None
    point=wait(lambda:widget('user'),'native GDM account')
    print('JR_WAYLAND_NATIVE_GDM_ACCOUNT_READY',flush=True)
    keyboard.key('enter')
    wait(lambda:widget('password'),'native password prompt')
    print('JR_WAYLAND_NATIVE_PASSWORD_PROMPT_READY',flush=True)
    def rejected():
        return subprocess.check_output(['journalctl','-b','--no-pager','-o','cat'],text=True,timeout=15).count('pam_unix(gdm-password:auth): authentication failure')
    before=rejected()
    keyboard.type('invalid-'+password)
    keyboard.key('enter')
    wait(lambda:rejected()>before,'native wrong-password rejection',seconds=40)
    wait(lambda:widget('password'),'focused native password field after rejection')
    assert subprocess.run(['pgrep','-u',str(uid),'-x','gnome-shell'],capture_output=True).returncode!=0
    print('JR_WAYLAND_NATIVE_WRONG_PASSWORD_REJECTED',flush=True)
    keyboard.select_all()
    keyboard.type(password)
    keyboard.key('enter')
    probe_errors=set()
    def ready():
        r=subprocess.run(['python3','-B','/usr/bin/qemu-session-switch.py','--probe-gnome-ready'],capture_output=True,text=True,timeout=60)
        detail=(r.returncode,(r.stdout+r.stderr)[-1500:])
        if r.returncode and detail not in probe_errors:
            print('JR_WAYLAND_GNOME_READY_PROBE',*detail,flush=True);probe_errors.add(detail)
        return r.returncode==0
    wait(ready,'native current-PID GNOME startup and session protocol')
    sessions=[]
    for row in subprocess.check_output(['loginctl','list-sessions','--no-legend'],text=True,timeout=15).splitlines():
        identifier=row.split()[0]
        text=subprocess.check_output(['loginctl','show-session',identifier,'-p','User','-p','Type','-p','Class'],text=True,timeout=15)
        values=dict(line.split('=',1) for line in text.splitlines() if '=' in line)
        if values.get('User')==str(uid) and values.get('Class')=='user':sessions.append(values)
    assert len(sessions)==1 and sessions[0]['Type']=='wayland','GNOME silently fell back to X11'
    assert subprocess.run(['pgrep','-u',str(uid),'-x','openbox'],capture_output=True).returncode!=0
    env=call('systemctl','--user','show-environment').stdout
    values=dict(line.split('=',1) for line in env.splitlines() if '=' in line)
    display=values.get('WAYLAND_DISPLAY','')
    assert display and '/' not in display,'Missing native Wayland display'
    info=(Path('/run/user')/str(uid)/display).stat()
    assert stat.S_ISSOCK(info.st_mode) and info.st_uid==uid
    # Exercise ordinary own-user preferences through unchanged native policy.
    # No root SetSession calls or authorization rules substitute for this.
    account_path='/org/freedesktop/Accounts/User'+str(uid)
    def select_mode(mode):
        call('--user-scope','python3','-B','-c',
            "import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from desktop_mode import save_login_selection;save_login_selection("+repr(mode)+")")
    for mode,session,kind in [('lite','jr-os-lite','x11'),('gnome','jr-wayland','wayland')]:
        select_mode(mode)
        for key,value in [('Session',session),('XSession',session),('SessionType',kind)]:
            reply=call('--user-scope','gdbus','call','--system','--dest','org.freedesktop.Accounts',
                '--object-path',account_path,'--method','org.freedesktop.DBus.Properties.Get',
                'org.freedesktop.Accounts.User',key).stdout.strip()
            assert reply=="(<'"+value+"'>,)",'Native session preference was not persisted'
        assert subprocess.run(['pgrep','-u',str(uid),'-x','openbox'],capture_output=True).returncode!=0
    print('JR_WAYLAND_OWN_SESSION_PREFERENCE_AUTHORIZED',flush=True)
    call('gsettings','set','org.gnome.desktop.interface','toolkit-accessibility','true')
    call('systemd-run','--user','--collect','--no-block','--unit=jr-wayland-settings','gnome-control-center','appearance')
    def settings():
        r=call('python3','-B','/usr/bin/qemu-accessible-widgets.py',check=False,timeout=60)
        if r.returncode:return False
        return any(w.get('name')=='Settings' and w.get('role') in ('frame','window') for w in json.loads(r.stdout))
    wait(settings,'actual native Settings accessible window')
    time.sleep(6)
    def locked():
        return 'true' in call('gdbus','call','--session','--dest','org.gnome.ScreenSaver',
            '--object-path','/org/gnome/ScreenSaver','--method','org.gnome.ScreenSaver.GetActive').stdout
    call('gdbus','call','--session','--dest','org.gnome.ScreenSaver',
        '--object-path','/org/gnome/ScreenSaver','--method','org.gnome.ScreenSaver.Lock')
    wait(locked,'native Wayland lock activation')
    keyboard.key('space')
    wait(lambda:widget('password',greeter=False),'focused native Wayland unlock prompt')
    before=rejected();keyboard.type('invalid-'+password);keyboard.key('enter')
    wait(lambda:rejected()>before,'native Wayland lock PAM rejection',seconds=40)
    assert locked(),'Incorrect password unlocked Wayland session'
    wait(lambda:widget('password',greeter=False),'focused lock prompt after rejection')
    keyboard.select_all();keyboard.type(password);keyboard.key('enter')
    wait(lambda:not locked(),'correct-password native Wayland unlock')
    assert ready(),'Native Wayland GNOME did not remain ready after unlock'
    print('JR_WAYLAND_NATIVE_LOCK_NEGATIVE_POSITIVE_PASSED',flush=True)
    # Exercise product preferences and real GDM boundaries, not two simultaneous
    # desktops or privileged AccountsService substitutions.
    boot_id=Path('/proc/sys/kernel/random/boot_id').read_text()
    sentinel=Path('/home/jr-test/.local/share/jr-wayland-switch-sentinel')
    call('--user-scope','python3','-B','-c',
         "from pathlib import Path;p=Path.home()/'.local/share/jr-wayland-switch-sentinel';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('Shared JR session data\\n')")
    def active(name):
        return subprocess.run(['pgrep','-u',str(uid),'-x',name],capture_output=True,timeout=10).returncode==0
    def session_identity(expected):
        found=[]
        for row in subprocess.check_output(['loginctl','list-sessions','--no-legend'],text=True,timeout=15).splitlines():
            identifier=row.split()[0]
            data=subprocess.check_output(['loginctl','show-session',identifier,'-p','User','-p','Class','-p','Type'],text=True,timeout=15)
            entry=dict(line.split('=',1) for line in data.splitlines() if '=' in line)
            if entry.get('User')==str(uid) and entry.get('Class')=='user':found.append((identifier,entry.get('Type')))
        if len(found)!=1 or found[0][1]!=expected:return None
        return found[0][0]
    identities={wait(lambda:session_identity('wayland'),'initial Wayland identity')}
    previous='gnome'
    for mode in ('lite','gnome','lite','gnome'):
        select_mode(mode)
        if previous=='gnome':call('--user-scope','gnome-session-quit','--logout','--no-prompt',check=False)
        else:call('--user-scope','openbox','--exit',check=False)
        wait(lambda:not active('gnome-shell') and not active('openbox'),'inactive desktop compositors exit')
        wait(lambda:widget('user'),'native GDM after logout')
        keyboard.key('enter');wait(lambda:widget('password'),'next native password prompt')
        keyboard.type(password);keyboard.key('enter')
        if mode=='lite':
            def chooser():
                r=call('xdotool','search','--name','^JR desktop mode$',check=False)
                if r.returncode:return False
                call('xdotool','windowfocus','--sync',r.stdout.splitlines()[0])
                return True
            wait(chooser,'actual remembered Lite chooser');keyboard.key('enter')
            wait(lambda:active('openbox') and not active('gnome-shell'),'exclusive Lite desktop')
            wait(lambda:call('systemctl','--user','is-active','jr-desktop.service',check=False).stdout.strip()=='active','JR Lite shell service')
            leftovers=subprocess.run(['pgrep','-u',str(uid),'-f','gnome-session-binary|/gsd-|localsearch'],capture_output=True,text=True,timeout=10)
            assert leftovers.returncode!=0,'Inactive GNOME services survived logout: '+leftovers.stdout
        else:
            wait(ready,'current-PID GNOME Wayland after Lite logout')
            assert not active('openbox') and not active('xss-lock'),'Inactive Lite desktop survived logout'
        identity=wait(lambda:session_identity('x11' if mode=='lite' else 'wayland'),'new native session type')
        assert identity not in identities,'No actual logout/login boundary'
        identities.add(identity)
        assert sentinel.read_text()=='Shared JR session data\n' and sentinel.stat().st_uid==uid
        assert Path('/proc/sys/kernel/random/boot_id').read_text()==boot_id,'Session switch rebooted'
        record=json.loads(Path('/home/jr-test/.config/jr-os-lite/desktop-mode.json').read_text())
        assert record['mode']==mode,'Selection lost across native login'
        print('JR_NATIVE_WAYLAND_LITE_SWITCH',json.dumps({'from':previous,'to':mode,'type':'x11' if mode=='lite' else 'wayland','new_session':True,'shared_home':True,'same_boot':True}),flush=True)
        previous=mode
    print('JR_WAYLAND_RUNTIME',json.dumps({'uid':uid,'session':sessions[0],
        'native_wayland_socket':display,'native_own_session_preferences':True,'native_settings_ui':True,'native_lock_negative_positive':True,'automatic_login':False,
        'product_wayland_entry_qualified':True,'repeated_native_switches':4,
        'default_new_account_route_qualified':False,'physical_hardware':False}),flush=True)
    print('JR_GNOME_WAYLAND_AUTHENTICATED',flush=True)
    print('JR_DEBIAN_DESKTOP_READY',flush=True)
    time.sleep(12)
except Exception:
    traceback.print_exc()
    print('JR_GNOME_WAYLAND_FAILED',flush=True)
    subprocess.run(['journalctl','-b','-n','100','--no-pager'])
    # Capture the actual new greeter context/registry failure, rather than
    # discarding libatspi stderr and misdiagnosing a visible GDM as absent.
    context=call('--describe',greeter=True,check=False)
    print('JR_WAYLAND_FAILED_GREETER_CONTEXT',context.stdout[-5000:],flush=True)
    subprocess.run(['journalctl','-b','--no-pager','-o','cat','-n','160',
                    '_COMM=at-spi2-registr','_COMM=at-spi-bus-laun','_COMM=gnome-shell'])
    raise
finally:
    try:
        if keyboard is not None:keyboard.close()
    except Exception:
        print('JR_GNOME_WAYLAND_FAILED',flush=True)
        raise
    finally:
        subprocess.run(['systemctl','poweroff'])
