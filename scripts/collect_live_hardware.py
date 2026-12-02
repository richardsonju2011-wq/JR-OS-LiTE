#!/usr/bin/env python3
"""Read bounded Linux metadata only; never open disks or run probing utilities.

For an independently authorized, qualified future external session only. This
collector neither authorizes that trial nor proves firmware-stage isolation.
"""
import json
from pathlib import Path

LIMIT = 65536


def collect(root=Path('/')):
    errors = []

    def read(relative):
        try:
            with (root / relative).open('rb') as stream:
                data = stream.read(LIMIT + 1)
            if len(data) > LIMIT:
                errors.append({'path': relative, 'error': 'exceeds metadata limit'})
                return None
            return data.decode('utf-8', errors='replace').replace('\0', ' ').strip()
        except OSError as error:
            errors.append({'path': relative, 'error': type(error).__name__})
            return None

    def attributes(pattern, names):
        result = []
        for path in sorted(root.glob(pattern)):
            result.append({'path': str(path.relative_to(root)), **{
                name: read(str((path/name).relative_to(root))) for name in names}})
        return result

    devices = []
    ufs = root/'sys/bus/platform/devices/112b0000.ufshci'
    # Presence of even an unbound platform host is a failed isolation observation.
    host_present = ufs.exists() or ufs.is_symlink()
    for block in sorted(root.glob('sys/class/block/*')):
        if block.name.startswith(('ram', 'loop', 'zram')):
            continue
        try:
            device = (block/'device').resolve(strict=True)
            # Do not dereference or open /dev paths. Only report bus ancestry.
            ancestry = str(device)
        except OSError:
            ancestry = None
        devices.append({'name': block.name,
                        'major_minor': read(str((block/'dev').relative_to(root))),
                        'ancestry': ancestry,
                        'ufs_ancestor': ancestry is not None and '112b0000.ufshci' in ancestry})
    live_status = read('sys/firmware/devicetree/base/soc/ufshci@112b0000/status')
    internal_seen = host_present or any(d['ufs_ancestor'] for d in devices)
    return {
        'format': 'jr-live-metadata-v1',
        'compatible': read('sys/firmware/devicetree/base/compatible'),
        'kernel': read('proc/sys/kernel/osrelease'),
        'ufs': {'host_present': host_present, 'live_dt_status': live_status,
                'internal_enumeration_seen': internal_seen,
                'observation': 'FAIL: stop trial' if internal_seen or live_status not in ('disabled',)
                               else 'No Linux UFS host observed; early/physical isolation still unqualified'},
        'blocks': devices,
        'display': attributes('sys/class/drm/card*-*', ['status', 'enabled', 'modes']),
        'input': attributes('sys/class/input/input*', ['name']),
        'audio_cards': read('proc/asound/cards'),
        'power': attributes('sys/class/power_supply/*', ['type', 'status', 'capacity']),
        'thermal': attributes('sys/class/thermal/thermal_zone*', ['type', 'temp']),
        'lsm': read('sys/kernel/security/lsm'),
        'lockdown': read('sys/kernel/security/lockdown'),
        'module_signature_enforced': read('sys/module/module/parameters/sig_enforce'),
        'errors': errors,
        'physical_qualification': False,
        'scope': 'Read-only observations, not functional peripheral tests or early firmware proof. Missing data stays unknown.'}


if __name__ == '__main__':
    print(json.dumps(collect(), indent=2))
