"""Build-only normalization of locked service-account creation dates.

The qualified 2026-12-05 image recorded day 20792 for these seven package-created
accounts. Preserve that exact metadata across build dates; never touch human or
base-image accounts, credential fields, aging policy, permissions or ownership.
This tool is invoked only in a disposable rootfs builder, not installed at runtime.
"""
import argparse
import os
from pathlib import Path
import stat

BUILD_DAY = b'20792'
ACCOUNTS = frozenset({'systemd-network', 'messagebus', 'pulse', 'polkitd',
                      'colord', 'gnome-initial-setup', 'Debian-gdm'})
LOCKED = (b'!', b'*', b'!!', b'!*')


def read_regular(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 65536:
            raise ValueError('Expected a bounded unlinked regular build account file')
        return stream.read(65537), info


def normalized(data, allowed):
    seen = set()
    result = []
    for line in data.splitlines(keepends=True):
        parts = line.split(b':')
        if len(parts) != 9:
            raise ValueError('Malformed account record')
        name = parts[0].decode('ascii')
        if name in seen:
            raise ValueError('Duplicate account record')
        seen.add(name)
        if name in allowed:
            if parts[1] not in LOCKED or not parts[2].isdigit():
                raise ValueError('Expected locked service account with numeric creation date')
            parts[2] = BUILD_DAY
        result.append(b':'.join(parts))
    if not allowed <= seen:
        raise ValueError('Missing expected locked service account')
    return b''.join(result)


def normalize(root):
    root = Path(root)
    if not (root/'.dockerenv').is_file():
        raise ValueError('Requires an explicitly selected disposable container root')
    passwd, _ = read_regular(root/'etc/passwd')
    services = {}
    for line in passwd.splitlines():
        fields = line.split(b':')
        if len(fields) != 7:
            raise ValueError('Malformed passwd record')
        name = fields[0].decode('ascii')
        if name in ACCOUNTS:
            if name in services or not fields[2].isdigit() or not 0 < int(fields[2]) < 1000:
                raise ValueError('Expected unique system UID for build service account')
            services[name] = int(fields[2])
    if services.keys() != ACCOUNTS:
        raise ValueError('Build service-account set differs from the qualified image')
    pending = []
    # Validate both files completely before any write. The builder is quiescent;
    # on any error it fails before archiving, rather than shipping a partial image.
    for name in ('shadow', 'shadow-'):
        path = root/'etc'/name
        before, info = read_regular(path)
        after = normalized(before, ACCOUNTS)
        pending.append((path, before, after, info))
    for path, before, after, info in pending:
        fd = os.open(path, os.O_RDWR | os.O_NOFOLLOW)
        with os.fdopen(fd, 'r+b') as stream:
            actual = os.fstat(stream.fileno())
            if (actual.st_dev, actual.st_ino) != (info.st_dev, info.st_ino) or stream.read() != before:
                raise ValueError('Build account file changed during normalization')
            stream.seek(0); stream.write(after); stream.truncate(); stream.flush()
            os.fsync(stream.fileno())
    return sorted(ACCOUNTS)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    args = parser.parse_args()
    names = normalize(args.root)
    print('JR_BUILD_LOCKED_SERVICE_DATE day=20792 accounts='+','.join(names))
