"""Run unchanged actual UI tests, then record the loaded notification binding."""
import json
import os
from pathlib import Path
import runpy
import sys

sys.path.insert(0, '/tmp/scripts')
runpy.run_path('/tmp/scripts/test_shell.py', run_name='__main__')
profile = os.environ['JR_CONTEXT_PROFILE']
record = {
    'profile':profile,
    'gi_loaded':'gi' in sys.modules,
    'shared_libraries':sorted({line.split()[-1] for line in
        Path('/proc/self/maps').read_text().splitlines()
        if len(line.split()) >= 6 and '.so' in line.split()[-1]}),
    'scope':'Read-only module/library observation after the unchanged native UI and actual D-Bus notification tests. RSS/CPU samples remain in the original desktop-verification.json; not a whole-OS/authentication result.'
}
Path('/out/binding-maps.json').write_text(json.dumps(record,indent=2)+'\n')
if profile == 'ctypes' and record['gi_loaded']:
    raise RuntimeError('The proposed binding still loaded Python introspection')
if profile == 'baseline' and not record['gi_loaded']:
    raise RuntimeError('The baseline did not exercise its original binding')
