"""Run a probe on the real disposable user's display, including GDM credentials."""
import os
from pathlib import Path
import pwd
import sys
import json

arguments = sys.argv[1:]
user_scope=arguments[:1]==['--user-scope']
if user_scope:arguments.pop(0)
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
source=None
def priority(process):
    try:
        name=(process/'comm').read_text().strip()
        if (username=='gnome-initial-setup' and name=='gnome-initial-s'
                and (process/'cmdline').read_bytes().split(b'\0')[0]==b'/usr/libexec/gnome-initial-setup'):
            # GTK4's actual native setup application owns the tree being
            # inspected; do not prefer a possibly different compositor bus.
            return -1
        if name=='python3':
            args=(process/'cmdline').read_bytes().split(b'\0')
            return 3 if b'/usr/share/jr-os-lite/shell.py' in args else 9
        return {'gnome-shell':0,'openbox':1,'gnome-initial-s':1,'gnome-session-b':2}.get(name,5)
    except OSError:
        return 4

for process in sorted(Path('/proc').iterdir(), key=priority):
    try:
        if not process.name.isdigit():continue
        # /proc directory ownership can become root for nondumpable clients;
        # their actual UID still comes from status, not directory ownership.
        status=dict(line.split(':',1) for line in (process/'status').read_text().splitlines())
        if int(status['Uid'].split()[0]) != user.pw_uid:
            continue
        values = dict(item.split(b'=', 1) for item in (process/'environ').read_bytes().split(b'\0') if b'=' in item)
        if b'DISPLAY' not in values or b'XAUTHORITY' not in values:
            continue
        source={'pid':int(process.name),'name':(process/'comm').read_text().strip(),
                'executable':(process/'cmdline').read_bytes().split(b'\0')[0].decode(errors='replace')}
        # GDM's greeter can use a private session bus, unlike the user's
        # systemd bus. Use the compositor's actual credentials for both.
        for key in ('DISPLAY', 'XAUTHORITY', 'DBUS_SESSION_BUS_ADDRESS', 'XDG_RUNTIME_DIR', 'XDG_SESSION_ID',
                    'AT_SPI_BUS_ADDRESS', 'DCONF_PROFILE', 'XDG_CURRENT_DESKTOP',
                    'XDG_SESSION_DESKTOP', 'XDG_SESSION_TYPE', 'XDG_SESSION_CLASS',
                    'XDG_DATA_DIRS', 'XDG_CONFIG_HOME',
                    'XDG_CONFIG_DIRS', 'GSETTINGS_SCHEMA_DIR', 'GSK_RENDERER', 'LANG', 'LC_ALL'):
            if key.encode() in values:
                environment[key] = values[key.encode()].decode()
        break
    except (OSError, ValueError, KeyError):
        continue
if arguments==['--describe']:
    print(json.dumps({'user':username,'uid':user.pw_uid,'source':source,'environment':environment}));sys.exit(0)
if not arguments:raise ValueError('A probe command is required')
if user_scope:
    if username!='jr-test':raise ValueError('User scope is only for the disposable human account')
    # Dropping UID alone leaves a process in the root check service's cgroup.
    # Polkit 126 resolves graphical sessions using systemd cgroup ownership;
    # normal JR applications are user-manager children. Match that context,
    # retaining the real active user and unchanged native authorization agent.
    arguments=['systemd-run','--user','--scope','--quiet','--collect','--',*arguments]
# Drop to the actual fixture UID/GID without creating extra PAM sessions or a
# forking runuser intermediary. Real login/unlock still goes through GDM/PAM.
os.execvp('setpriv', ['setpriv','--reuid',str(user.pw_uid),'--regid',str(user.pw_gid),
                     '--init-groups','--no-new-privs','--inh-caps=-all','--reset-env','--','env',
                     *[f'{key}={value}' for key, value in environment.items()], *arguments])
