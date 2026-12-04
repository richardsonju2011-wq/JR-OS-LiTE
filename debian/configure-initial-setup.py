"""Keep the real two-dimensional account wizard independent of 3D startup.

GNOME Shell/Mutter and ordinary applications retain their renderer defaults.
No account, password, PAM, Polkit or lock policy is changed.
"""
import os
from pathlib import Path
import subprocess

if os.name != 'posix' or os.geteuid() != 0 or not Path('/.dockerenv').is_file():
    raise PermissionError('Run only in the disposable Debian rootfs builder')
entry = Path('/usr/share/applications/gnome-initial-setup.desktop')
original = Path('/usr/share/jr-os-lite/upstream-launchers/gnome-initial-setup.desktop')
text = entry.read_text()
command = 'Exec=/usr/libexec/gnome-initial-setup\n'
if text.count(command) != 1 or original.exists():
    raise RuntimeError('Unexpected native account launcher; refusing a guessed rewrite')
original.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(['dpkg-divert', '--local', '--rename', '--divert', str(original), '--add', str(entry)], check=True)
entry.write_text(text.replace(command, 'Exec=env GSK_RENDERER=cairo /usr/libexec/gnome-initial-setup\n'))
entry.chmod(0o644)
print('JR_NATIVE_ACCOUNT_GTK_RENDERER cairo; GNOME/Mutter and authentication unchanged')
