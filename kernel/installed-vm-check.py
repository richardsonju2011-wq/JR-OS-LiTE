#!/usr/bin/env python3
"""VM-only installed-disk desktop/restart/reboot/security qualification."""
import json
import os
from pathlib import Path
import subprocess
import time

if not __debug__:
    raise RuntimeError('Assertions must remain enabled')
fd = os.open('/dev/ttyAMA0', os.O_WRONLY)
os.dup2(fd, 1); os.dup2(fd, 2); os.close(fd)
uid = subprocess.check_output(['id', '-u', 'jr-test'], text=True).strip()
env = dict(os.environ, DISPLAY=':0', XAUTHORITY='/home/jr-test/.Xauthority',
           XDG_RUNTIME_DIR='/run/user/' + uid,
           DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/' + uid + '/bus')

def user(*args):
    helper=Path('/usr/bin/qemu-user-command.py')
    arguments=(['python3','-B',str(helper),*args] if helper.is_file()
               else ['runuser','-u','jr-test','--',*args])
    return subprocess.check_output(arguments,
                                   env=env, text=True, timeout=30).strip()

def ready():
    for _ in range(90):
        try:
            assert user('systemctl', '--user', 'is-active', 'jr-desktop.service') == 'active'
            windows=user('xwininfo','-root','-tree')
            assert any(title in windows for title in ('"JR OS Lite Desktop"','"JR OS Lite"'))
            return user('systemctl', '--user', 'show', 'jr-desktop.service', '-p', 'MainPID', '--value')
        except (AssertionError, subprocess.SubprocessError):
            time.sleep(1)
    raise RuntimeError('Installed native desktop missing')

try:
    ready()
    subprocess.run(['/usr/bin/qemu-security-check', '--controls-only'], check=True, timeout=60)
    state = Path('/var/lib/jr-installed-test.json')
    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if not state.exists():
        restarts = []
        for _ in range(5):
            old = ready()
            user('systemctl', '--user', 'restart', 'jr-desktop.service')
            new = ready()
            assert old != new
            restarts.append({'old_pid': old, 'new_pid': new})
        with state.open('x') as stream:
            json.dump({'first_boot': boot, 'desktop_restarts': restarts}, stream)
            stream.flush(); os.fsync(stream.fileno())
        os.sync()
        subprocess.run(['systemctl', '--no-wall', 'reboot'], check=True)
    else:
        result = json.loads(state.read_text())
        assert result['first_boot'] != boot
        result.update(second_boot=boot, native_desktop=True, security_replayed=True)
        state.write_text(json.dumps(result, indent=2) + '\n')
        os.sync()
        print('JR_INSTALLED_DESKTOP_REBOOT_READY', flush=True)
        subprocess.run(['systemctl', '--no-wall', 'poweroff'], check=True)
except BaseException as error:
    print('JR_INSTALLED_FAILED ' + repr(error), flush=True)
    subprocess.run(['systemctl', '--no-wall', 'poweroff'])
    raise
