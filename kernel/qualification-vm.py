#!/usr/bin/env python3
"""Bounded VM qualification, with persistent evidence across one real reboot."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
if not __debug__: raise RuntimeError('Qualification assertions must remain enabled')

console = os.open('/dev/ttyAMA0', os.O_WRONLY)
os.dup2(console, 1); os.dup2(console, 2); os.close(console)
base = Path('/var/lib/jr-qualification')
base.mkdir(mode=0o700, exist_ok=True)
uid = int(subprocess.check_output(['id','-u','jr-test'],text=True))
user_env = dict(os.environ, XDG_RUNTIME_DIR=f'/run/user/{uid}',
 DBUS_SESSION_BUS_ADDRESS=f'unix:path=/run/user/{uid}/bus',DISPLAY=':0',
 XAUTHORITY='/home/jr-test/.Xauthority')

def command(args, *, user=False):
    if user:
        helper=Path('/usr/bin/qemu-user-command.py')
        args = (['python3','-B',str(helper),*args] if helper.is_file()
                else ['runuser','-u','jr-test','--',*args])
    return subprocess.check_output(args,env=user_env,text=True,stderr=subprocess.STDOUT,timeout=40).strip()

def desktop_ready():
    deadline = time.monotonic()+90
    while time.monotonic() < deadline:
        try:
            assert command(['systemctl','--user','is-active','jr-desktop.service'],user=True)=='active'
            windows=command(['xwininfo','-root','-tree'],user=True)
            assert any(title in windows for title in ('"JR OS Lite Desktop"','"JR OS Lite"'))
            return
        except (AssertionError, subprocess.SubprocessError):
            time.sleep(1)
    raise RuntimeError('Native desktop did not become ready')

def android_processes():
    found=[]
    for path in Path('/proc').glob('[0-9]*/comm'):
        try:
            name=path.read_text().strip()
            if name in ('crosvm','waydroid','adb','lxc-start'): found.append(name)
        except OSError: pass
    return found

def sample():
    desktop_ready()
    assert not android_processes(), 'Android runtime unexpectedly active'
    for unit in ('graphical.target','display-manager.service','systemd-logind.service'):
        assert command(['systemctl','is-active',unit])=='active', unit
    pid=int(command(['systemctl','--user','show','jr-desktop.service','-p','MainPID','--value'],user=True))
    status={line.split(':',1)[0]:line.split(':',1)[1].strip()
            for line in Path(f'/proc/{pid}/status').read_text().splitlines() if ':' in line}
    mem={line.split(':')[0]:int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines()}
    return {'monotonic_seconds':time.monotonic(),'pid':pid,
            'desktop_rss_kib':int(status['VmRSS'].split()[0]),
            'desktop_peak_rss_kib':int(status['VmHWM'].split()[0]),
            'mem_available_kib':mem['MemAvailable'],'mem_total_kib':mem['MemTotal']}

def persist(name,data):
    path=base/name
    with path.open('w') as stream:
        json.dump(data,stream,indent=2); stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    os.sync()

def unlock_for_visible_installer():
    def locked():
        return subprocess.run(['pgrep','-u',str(uid),'-x','i3lock'],capture_output=True).returncode==0
    if not locked():
        return
    # Stability sampling can legitimately cross the normal idle-lock timeout.
    # Do not drive widgets hidden underneath it, kill it or disable its policy.
    secret=Path('/root/jr-ci-password').read_text().strip()
    def keys(*args, text=None):
        subprocess.run(['python3','-B','/usr/bin/qemu-user-command.py','xdotool',*args],
                       input=text,text=True,capture_output=True,check=True,timeout=40)
    keys('key','Escape')
    keys('type','--delay','80','--clearmodifiers','--file','-',text='invalid-'+secret)
    keys('key','Return');time.sleep(5)
    assert locked(), 'Wrong password removed the installer fixture native lock'
    keys('key','Escape')
    keys('type','--delay','80','--clearmodifiers','--file','-',text=secret)
    keys('key','Return')
    end=time.monotonic()+45
    while locked() and time.monotonic()<end:
        time.sleep(1)
    assert not locked(), 'Native lock did not accept the disposable password'
    command(['xset','dpms','force','on'],user=True)
    print('JR_INSTALLER_NATIVE_LOCK_WRONG_DENIED_CORRECT_ACCEPTED',flush=True)

def capture_real_try_install():
    if not Path('/usr/bin/qemu-user-command.py').is_file():
        return  # Historical lightweight fixture has no Build 020 shell.
    width,height=map(int,command(['xdotool','getdisplaygeometry'],user=True).split())
    # Native button position from the actual fixed-left JR taskbar layout.
    # Require the real product window afterward; a click alone is not a pass.
    if width<1280 or height<768:
        raise RuntimeError('Unexpected virtual desktop layout for Try/Install capture')
    command(['xdotool','mousemove','325',str(height-20),'click','1'],user=True)
    end=time.monotonic()+30
    windows=[]
    while time.monotonic()<end:
        try:
            windows=command(['xdotool','search','--onlyvisible','--name','^Welcome to JR OS Lite$'],user=True).splitlines()
            if windows:break
        except subprocess.SubprocessError:
            pass
        time.sleep(1)
    if not windows:raise RuntimeError('Actual Try/Install screen did not open')
    if android_processes():raise RuntimeError('Unexpected Android runtime during Try/Install')
    print('JR_REAL_TRY_INSTALL_WINDOW_VISIBLE',width,height,flush=True)
    time.sleep(7)  # Original five-second framebuffer capture, no pixel editing.
    before=sample()['pid']
    # XDestroyWindow (xdotool windowclose) bypasses Tk's close protocol.
    # Send the same EWMH request as the window-manager close button instead.
    command(['wmctrl','-ic',hex(int(windows[0]))],user=True)
    end=time.monotonic()+30
    while time.monotonic()<end:
        try:
            remaining=command(['xdotool','search','--onlyvisible','--name','^Welcome to JR OS Lite$'],user=True).splitlines()
        except subprocess.CalledProcessError:
            remaining=[]
        if windows[0] not in remaining:break
        time.sleep(1)
    else:raise RuntimeError('Try/Install window did not close normally')
    assert sample()['pid']==before, 'Closing Try/Install restarted the JR desktop'
    print('JR_REAL_TRY_INSTALL_NORMAL_CLOSE_DESKTOP_RETAINED',flush=True)

try:
    desktop_ready()
    subprocess.run(['/usr/bin/qemu-security-check','--controls-only'],check=True,timeout=60)
    boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    state=base/'first-boot.json'
    if not state.exists():
        restarts=[]
        for index in range(5):
            old=sample()['pid']
            command(['systemctl','--user','restart','jr-desktop.service'],user=True)
            current=sample()
            assert current['pid'] != old
            restarts.append(current)
        samples=[]
        start=time.monotonic()
        for index in range(61):
            samples.append(sample())
            print('JR_STABILITY_SAMPLE '+json.dumps(samples[-1]),flush=True)
            if index<60: time.sleep(10)
        assert time.monotonic()-start >= 600
        duration=time.monotonic()-start
        assert len({s['pid'] for s in samples}) == 1, 'Unplanned desktop restart during stability window'
        unlock_for_visible_installer()
        capture_real_try_install()
        gui_command=(['python3','-B','/usr/bin/qemu-user-command.py']
                     if Path('/usr/bin/qemu-user-command.py').is_file()
                     else ['runuser','-u','jr-test','--'])
        subprocess.run([*gui_command,'python3','/usr/bin/qualification-gui.py'],
                       env=user_env,check=True,timeout=420)
        installer=json.loads(Path('/home/jr-test/installer-result.json').read_text())
        persist('first-boot.json',{'boot_id':boot_id,'desktop_restarts':restarts,
                 'samples':samples,'stability_seconds':duration,'installer':installer})
        print('JR_REBOOT_REQUESTED',flush=True)
        subprocess.run(['systemctl','--no-wall','reboot'],check=True,timeout=30)
    else:
        first=json.loads(state.read_text())
        assert first['boot_id'] != boot_id, 'No actual kernel reboot occurred'
        after=sample()
        binder_devices={name:Path('/dev/'+name).exists() for name in ('binder','hwbinder','vndbinder','kvm')}
        android={'processes':android_processes(),'devices':binder_devices,
          'tools':{name:shutil.which(name) for name in ('crosvm','waydroid','lxc-start','weston','sway')},
          'session':'X11','runtime_started':False,'physical_kvm_qualified':False,
          'scope':'Read-only availability observations; QEMU TCG does not establish target KVM or Mali support.'}
        result={**first,'second_boot_id':boot_id,'after_reboot':after,'android_prerequisites':android,
          'same_kernel_release':command(['uname','-r']),
          'failed_units':command(['systemctl','--failed','--no-legend','--plain']),
          'root_mount':next(line for line in Path('/proc/mounts').read_text().splitlines() if line.split()[1]=='/'),
          'active_lsms':Path('/sys/kernel/security/lsm').read_text().strip(),
          'lockdown':Path('/sys/kernel/security/lockdown').read_text().strip(),
          'physical_qualified':False,'scope':'Bounded VM run, not long-duration or hardware stability qualification.'}
        assert not result['android_prerequisites']['processes']
        persist('result.json',result)
        print('JR_EXTENDED_REBOOT_PASSED',flush=True)
        subprocess.run(['systemctl','--no-wall','poweroff'],check=True,timeout=30)
except BaseException as error:
    print('JR_EXTENDED_FAILED '+repr(error),flush=True)
    subprocess.run(['journalctl','-b','-u','gdm','-u','lightdm','-u','systemd-logind','--no-pager'],check=False)
    subprocess.run(['systemctl','--no-wall','poweroff'],check=False)
    raise
