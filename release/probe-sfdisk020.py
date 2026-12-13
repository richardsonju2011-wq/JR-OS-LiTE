"""Actual matching sfdisk/parser probe on new regular files, never devices."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

assert Path('/.dockerenv').is_file()
output = Path('/evidence')
output.mkdir(exist_ok=True)
records = []
with tempfile.TemporaryDirectory(prefix='jr-sfdisk-') as name:
    for merged in (False, True):
        image = Path(name) / ('merged.img' if merged else 'separate.img')
        with image.open('xb') as stream:
            stream.truncate(16 * 1024 * 1024)
        assert image.is_file() and not image.is_symlink()
        env = {'LVM_SUPPRESS_FD_WARNINGS': '1'}  # matching upstream helper
        initial = subprocess.run(['/usr/sbin/sfdisk', str(image)], input='label: dos\n',
                                 text=True, capture_output=True, env=env, timeout=30)
        assert initial.returncode == 0, initial.stderr
        result = subprocess.run(['/usr/sbin/sfdisk', '--force', '--append', str(image)],
            input='start=2048 size=30720\nwrite\n', text=True, env=env, timeout=30,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merged else subprocess.PIPE)
        table = subprocess.run(['/usr/sbin/sfdisk', '--json', str(image)],
                               text=True, capture_output=True, check=True, timeout=30)
        partitions = json.loads(table.stdout)['partitiontable']['partitions']
        assert len(partitions) == 1 and partitions[0]['start'] == 2048 and partitions[0]['size'] == 30720
        records.append({'merged': merged, 'exit_code': result.returncode,
            'stdout': result.stdout, 'stderr': result.stderr,
            'upstream_parser_match': re.search(r'Created a new partition (\d+)', result.stdout) is not None,
            'actual_partition_table': json.loads(table.stdout),
            'image_sha256': hashlib.sha256(image.read_bytes()).hexdigest()})
report = {'physical_devices_accessed': False, 'sfdisk_version': subprocess.check_output(
    ['/usr/sbin/sfdisk', '--version'], text=True).strip(), 'records': records}
(output / 'sfdisk-probe.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
