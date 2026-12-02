#!/usr/bin/env python3
"""Exercise real packaged ARM64 crosvm CLI and preserve sandbox defaults."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, '/input/scripts')
from android_runtime import build_command
from types import SimpleNamespace

out = Path('/out')
report = {'scope':'ARM64 crosvm binary/CLI probe in disposable qualification container',
          'guest_boot_qualified':False, 'sandbox_runtime_qualified':False,
          'sandbox_disabled':False, 'kvm_present':Path('/dev/kvm').exists()}
for name, args in {'version':['crosvm','--version'], 'run-help':['crosvm','run','--help'],
                   'packages':['dpkg-query','-W']}.items():
    result = subprocess.run(args, text=True, capture_output=True, timeout=15)
    (out/f'crosvm-{name}.txt').write_text(result.stdout+result.stderr)
    report[name+'_returncode'] = result.returncode
    if name != 'packages' and result.returncode:
        raise RuntimeError('Actual crosvm binary failed '+name)
with (out/'guest/kernel-ranchu').open('rb') as kernel:
    args = build_command('crosvm', out/'probe.sock', kernel.fileno(), None, [],
                         SimpleNamespace(memory_mib=1024, cpus=1, kernel_params='console=ttyAMA0'), None)
    assert '--disable-sandbox' not in args
    result = subprocess.run(args, pass_fds=[kernel.fileno()], text=True,
                            capture_output=True, timeout=30)
    (out/'crosvm-attempt.txt').write_text(result.stdout+result.stderr)
    report['actual_command'] = args
    report['attempt_returncode'] = result.returncode
(out/'crosvm-probe.json').write_text(json.dumps(report, indent=2)+'\n')
