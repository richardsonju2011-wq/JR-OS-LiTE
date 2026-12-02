#!/usr/bin/env python3
"""Extract only a regular GPT file's root partition; verify clean VM shutdown."""
from pathlib import Path
import json
import subprocess
import sys
sys.path.insert(0, '/input/scripts')
from inspect_image import inspect_image

folder = Path(sys.argv[1])
image = folder / 'installed-from-gui.img'
report = inspect_image(image)
part = next(p for p in report['partitions'] if p['number'] == 3)
root = folder / 'installed-root.ext4'
with image.open('rb') as source, root.open('xb') as target:
    source.seek(part['first_lba'] * 512)
    remaining = part['size_bytes']
    while remaining:
        data = source.read(min(1048576, remaining))
        if not data:
            raise ValueError('Short root partition')
        target.write(data)
        remaining -= len(data)
with (folder / 'installed-fsck.txt').open('w') as log:
    subprocess.run(['e2fsck', '-f', '-n', str(root)], stdout=log,
                   stderr=subprocess.STDOUT, check=True)
subprocess.run(['debugfs', '-R', 'dump /var/lib/jr-installed-test.json ' +
                str(folder / 'installed-guest.json'), str(root)], check=True)
result = json.loads((folder / 'installed-guest.json').read_text())
assert result['native_desktop'] and result['security_replayed']
assert result['first_boot'] != result['second_boot']
assert len(result['desktop_restarts']) == 5
