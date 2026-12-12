"""Reset only staged generic-image identity after native package installation."""
import argparse
import json
from pathlib import Path
import re
import stat


def normalize(root):
    root = Path(root).resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Expected a separate staged image tree')
    for name in ('etc', 'var', 'var/lib', 'var/lib/dbus'):
        if not stat.S_ISDIR((root / name).lstat().st_mode):
            raise ValueError('Unexpected staged identity directory: ' + name)
    machine = root / 'etc/machine-id'
    dbus = root / 'var/lib/dbus/machine-id'
    # Validate both leaves before any mutation. Never truncate through a link
    # or modify another file sharing this inode.
    info = machine.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('Unsafe staged system machine-id')
    for path in (machine, dbus):
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode):
            if path != dbus or str(path.readlink()) != '/etc/machine-id':
                raise ValueError('Unexpected staged machine-id link')
        elif not stat.S_ISREG(info.st_mode) or info.st_size > 33:
            raise ValueError('Unexpected staged machine-id file')
        elif not re.fullmatch(rb'(?:[0-9a-f]{32}\n?)?', path.read_bytes()):
            raise ValueError('Unexpected staged machine-id contents')
    machine.write_bytes(b'')
    if not dbus.is_symlink():
        dbus.unlink()
        dbus.symlink_to('/etc/machine-id')
    return {'scope': 'Staged generic image only; normal per-device identity is generated at first boot.',
            'template_machine_id_empty': True, 'dbus_link': '/etc/machine-id',
            'runtime_linker_cache_changed': False, 'builder_aux_cache_removed': False}


if __name__ == '__main__':
    if not Path('/.dockerenv').is_file():
        raise PermissionError('Disposable build container only')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    print(json.dumps(normalize(parser.parse_args().root), indent=2))
