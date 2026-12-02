#!/usr/bin/env python3
"""VM-only native installer test; real widgets/backend and a real GPT candidate."""
import json
from pathlib import Path
import sys
import tkinter as tk
from unittest.mock import patch
if not __debug__: raise RuntimeError('Qualification assertions must remain enabled')

sys.path.insert(0, '/usr/share/jr-os-lite')
import installer
from inspect_image import inspect_image

home = Path.home()
source, output = home/'source.img', home/'installed.img'
expected = (home/'expected.sha256').read_text().split()[0]

def widgets(parent):
    for child in parent.winfo_children():
        yield child
        yield from widgets(child)

def exercise(destination, expected_status, *, output_root=None):
    root = tk.Tk()
    seen, errors, mapped = [], [], []
    def poll():
        mapped.append(bool(root.winfo_ismapped()))
        for widget in widgets(root):
            if widget.winfo_class() == 'TLabel' and widget.cget('textvariable'):
                value = root.getvar(widget.cget('textvariable'))
                if expected_status in value:
                    seen.append(value)
                    root.quit()
                    return
        root.after(100, poll)
    def start():
        try:
            buttons = {w.cget('text'):w for w in widgets(root) if w.winfo_class() == 'TButton'}
            existed = destination.exists()
            buttons['Create image file'].invoke()
            assert destination.exists() == existed, 'Unreviewed selection changed destination'
            buttons['Review selection'].invoke()
            buttons['Create image file'].invoke()
            poll()
        except BaseException as error:
            errors.append(str(error)); root.quit()
    root.after(0, start)
    timer = root.after(360000, root.quit)
    try:
        # Inject only the real window handle for UI automation. No filesystem,
        # checksum, GPT validation or installer worker behavior is mocked.
        with patch('tkinter.Tk', return_value=root):
            installer.launch_installer(str(source), str(destination), expected, output_root=output_root)
        root.after_cancel(timer)
        assert not errors and seen and any(mapped), (errors, seen, mapped)
        return seen[-1]
    finally:
        root.destroy()

deployed_root=Path(__import__('os').environ['XDG_RUNTIME_DIR'])/'jr-installer'
assert deployed_root.is_dir()
exercise(deployed_root/'too-large.img', '64 MiB', output_root=deployed_root)
assert not (deployed_root/'too-large.img').exists()
exercise(home/'invalid.txt', 'extension')
assert not (home/'invalid.txt').exists()
exercise(output, 'GPT and SHA-256 matched.')
report = inspect_image(output)
assert report['sha256'] == expected
exercise(output, 'already exists')
assert inspect_image(output)['sha256'] == expected
assert not list(home.glob('.jr-install-*'))
(home/'installer-result.json').write_text(json.dumps({
    'native_gui':True,'review_gate':True,'invalid_extension_rejected':True,
    'existing_destination_rejected':True,'actual_candidate_copied':True,
    'deployed_volatile_limit_enforced':True,'deployed_large_image_copy_qualified':False,
    'sha256':expected,'size_bytes':output.stat().st_size,
    'scope':'Deployed 64 MiB temporary limit checked; full candidate uses standalone file-workspace GUI. Regular-file copy, not physical disk installation or full deployed-installer readiness.'
},indent=2)+'\n')
print('JR_LIVE_INSTALLER_GUI_PASSED', flush=True)
