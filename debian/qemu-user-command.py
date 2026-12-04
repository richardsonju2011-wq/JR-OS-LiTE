"""Run a probe on the real disposable user's display, including GDM credentials."""
import os
from pathlib import Path
import pwd
import sys

arguments = sys.argv[1:]
username = 'jr-test'
if arguments[:1] == ['--greeter']:
    username = 'Debian-gdm'
    arguments.pop(0)
elif arguments[:1] == ['--initial-setup']:
    username = 'gnome-initial-setup'
    arguments.pop(0)
user = pwd.getpwnam(username)
environment = {'DBUS_SESSION_BUS_ADDRESS': f'unix:path=/run/user/{user.pw_uid}/bus',
               'XDG_RUNTIME_DIR': f'/run/user/{user.pw_uid}'}
def priority(process):
    try:
        return {'gnome-shell':0,'openbox':1,'python3':2}.get((process/'comm').read_text().strip(),3)
    except OSError:
        return 4

for process in sorted(Path('/proc').iterdir(), key=priority):
    try:
        if not process.name.isdigit() or process.stat().st_uid != user.pw_uid:
            continue
        values = dict(item.split(b'=', 1) for item in (process/'environ').read_bytes().split(b'\0') if b'=' in item)
        if b'DISPLAY' not in values or b'XAUTHORITY' not in values:
            continue
        # GDM's greeter can use a private session bus, unlike the user's
        # systemd bus. Use the compositor's actual credentials for both.
        for key in ('DISPLAY', 'XAUTHORITY', 'DBUS_SESSION_BUS_ADDRESS', 'XDG_RUNTIME_DIR', 'XDG_SESSION_ID',
                    'AT_SPI_BUS_ADDRESS', 'DCONF_PROFILE', 'XDG_DATA_DIRS', 'XDG_CONFIG_HOME',
                    'XDG_CONFIG_DIRS', 'GSETTINGS_SCHEMA_DIR', 'LANG', 'LC_ALL'):
            if key.encode() in values:
                environment[key] = values[key.encode()].decode()
        break
    except (OSError, ValueError):
        continue
os.execvp('runuser', ['runuser', '-u', user.pw_name, '--', 'env',
                     *[f'{key}={value}' for key, value in environment.items()], *arguments])
