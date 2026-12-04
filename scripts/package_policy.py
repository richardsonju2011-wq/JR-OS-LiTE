"""Protect JR's boot compatibility packages while retaining signed Debian APT."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

POLICY = Path('/usr/share/jr-os-lite/package-policy.json')
CRITICAL = ('systemd', 'systemd-sysv', 'libsystemd-shared', 'libsystemd0',
            'libpam-systemd', 'libnss-systemd', 'udev', 'libudev1',
            'at-spi2-core', 'at-spi2-common', 'libatspi2.0-0t64')
BLOCKED_FAMILIES = 'systemd* libsystemd* libudev* udev linux-image* linux-headers* jr-os-lite* at-spi2-* libatspi*'


def render_preferences(versions):
    if not versions or not {'systemd', 'libsystemd-shared'}.issubset(versions):
        raise ValueError('The systemd compatibility family must be inventoried')
    records = ['# Generated JR RC1 compatibility guard. Qualified releases must refresh these pins.\n']
    for name, version in sorted(versions.items()):
        if name not in CRITICAL or not re.fullmatch(r'[0-9A-Za-z.+:~_-]+', version):
            raise ValueError('Invalid protected package/version')
        records.append(f'Package: {name}:any\nPin: version {version}\nPin-Priority: 1001\n')
    records.append(f'Package: {BLOCKED_FAMILIES}\nPin: version *\nPin-Priority: -1\n')
    return '\n'.join(records)


def configure_rootfs():
    if os.name != 'posix' or os.geteuid() != 0:
        raise PermissionError('Run only as root in the disposable Debian image builder')
    versions = {}
    for name in CRITICAL:
        result = subprocess.run(['dpkg-query', '-W', '-f=${db:Status-Status} ${Version}', name],
                                capture_output=True, text=True, check=False)
        if result.returncode == 0 and result.stdout.startswith('installed '):
            versions[name] = result.stdout.split()[1]
    preferences = render_preferences(versions)
    Path('/etc/apt/preferences.d/99-jr-compatibility').write_text(preferences)
    subprocess.run(['apt-mark', 'hold', *sorted(versions)], check=True)
    overrides = {}
    manifest = Path('/usr/share/jr-os-lite/compatibility/atspi-runtime.json')
    if manifest.is_file():
        record = json.loads(manifest.read_text())
        overrides['/usr/libexec/at-spi2-registryd'] = record['daemon_sha256']
    POLICY.write_text(json.dumps({'schema': 1, 'protected_versions': versions,
        'userspace_overrides': overrides,
        'updates': 'manual', 'repositories': 'signed Debian sources only',
        'notice': 'Core security updates require a JR-qualified compatibility package. '
                  'These RC1 holds are not production security qualification.'}, indent=2)+'\n')


def verify_installed_policy():
    data = json.loads(POLICY.read_text())
    versions = data['protected_versions']
    render_preferences(versions)
    held = set(subprocess.check_output(['apt-mark', 'showhold'], text=True).splitlines())
    for name, expected in versions.items():
        actual = subprocess.check_output(['dpkg-query', '-W', '-f=${Version}', name], text=True)
        if actual != expected or name not in held:
            raise RuntimeError(f'JR compatibility guard needs repair for {name}; App Center is unavailable')
    for path, expected in data.get('userspace_overrides', {}).items():
        if (path != '/usr/libexec/at-spi2-registryd' or not re.fullmatch(r'[0-9a-f]{64}', expected)
                or hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected):
            raise RuntimeError('JR userspace compatibility integrity needs repair; App Center is unavailable')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--configure-rootfs', action='store_true')
    args = parser.parse_args()
    if args.configure_rootfs: configure_rootfs()
    else: print(json.dumps(verify_installed_policy(), indent=2))
