"""Install the hash-checked userspace override only in a disposable rootfs build.

No kernel, PAM, authentication or lock configuration is changed.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess

def validate_component(build, version, architecture):
    record = json.loads((build/'runtime.json').read_text())
    if (not isinstance(record, dict) or type(record.get('schema')) is not int or record['schema'] != 1
            or version != '2.56.2-1+deb13u2' or record.get('debian_source_version') != version):
        raise ValueError('Userspace compatibility source/version mismatch')
    for name, field in [('at-spi2-registryd', 'daemon_sha256'), ('registration.patch', 'patch_sha256')]:
        path = build/name
        if path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record.get(field):
            raise ValueError('Userspace compatibility integrity mismatch: '+name)
    header = (build/'at-spi2-registryd').read_bytes()[:20]
    machines = {'arm64': 183, 'amd64': 62}
    if (architecture not in machines or len(header) < 20 or header[:6] != b'\x7fELF\x02\x01'
            or struct.unpack_from('<H', header, 18)[0] != machines[architecture]):
        raise ValueError('Userspace compatibility ELF architecture mismatch')
    return record

def main():
    if os.name != 'posix' or os.geteuid() != 0 or not Path('/.dockerenv').is_file():
        raise PermissionError('Requires the disposable Debian rootfs build container')
    build = Path('/opt/jr-build-atspi')
    version = subprocess.check_output(['dpkg-query', '-W', '-f=${Version}', 'at-spi2-core'], text=True)
    architecture = subprocess.check_output(['dpkg', '--print-architecture'], text=True).strip()
    record = validate_component(build, version, architecture)
    binary, patch = build/'at-spi2-registryd', build/'registration.patch'
    target = Path('/usr/libexec/at-spi2-registryd')
    original = Path(str(target)+'.debian')
    if not target.is_file() or target.is_symlink() or original.exists():
        raise ValueError('Unexpected existing userspace diversion')
    record['original_daemon_sha256'] = hashlib.sha256(target.read_bytes()).hexdigest()
    subprocess.run(['dpkg-divert', '--local', '--rename', '--divert', str(original), '--add', str(target)], check=True)
    shutil.copyfile(binary, target)
    target.chmod(0o755)
    if hashlib.sha256(original.read_bytes()).hexdigest() != record['original_daemon_sha256']:
        raise ValueError('Original diverted daemon changed')
    record['runtime_path'] = str(target)
    record['notice'] = ('JR userspace override: only RegisterClient timeout 1s to 30s; '
                        'not an unmodified Debian binary or production security qualification. '
                        'Debian copyright and original diverted binary retained; updates require compatibility review.')
    destination = Path('/usr/share/jr-os-lite/compatibility')
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(patch, destination/'atspi-registration.patch')
    (destination/'atspi-runtime.json').write_text(json.dumps(record, indent=2)+'\n')
    print('JR_ATSPI_COMPATIBILITY_INSTALLED', version, record['daemon_sha256'])

if __name__ == '__main__':
    main()
