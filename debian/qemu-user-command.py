"""Run a probe on the real disposable user's display, including GDM credentials."""
import os
from pathlib import Path
import pwd
import sys

user = pwd.getpwnam('jr-test')
environment = {'DBUS_SESSION_BUS_ADDRESS': f'unix:path=/run/user/{user.pw_uid}/bus',
               'XDG_RUNTIME_DIR': f'/run/user/{user.pw_uid}'}
for process in Path('/proc').iterdir():
    try:
        if not process.name.isdigit() or process.stat().st_uid != user.pw_uid:
            continue
        if (process/'comm').read_text().strip() not in ('gnome-shell', 'openbox'):
            continue
        values = dict(item.split(b'=', 1) for item in (process/'environ').read_bytes().split(b'\0') if b'=' in item)
        for key in ('DISPLAY', 'XAUTHORITY'):
            if key.encode() in values:
                environment[key] = values[key.encode()].decode()
        break
    except (OSError, ValueError):
        continue
os.execvp('runuser', ['runuser', '-u', user.pw_name, '--', 'env',
                     *[f'{key}={value}' for key, value in environment.items()], *sys.argv[1:]])
