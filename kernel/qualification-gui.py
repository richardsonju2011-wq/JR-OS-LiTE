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
rss_samples = []

def widgets(parent):
    for child in parent.winfo_children():
        yield child
        yield from widgets(child)

def exercise(destination, expected_status, *, output_root=None, cancel=False):
    root = tk.Tk()
    seen, errors, mapped, transfers = [], [], [], []
    stopped = False
    def poll():
        nonlocal stopped
        rss_samples.append(int(next(line.split()[1] for line in
            Path('/proc/self/status').read_text().splitlines() if line.startswith('VmRSS:'))))
        mapped.append(bool(root.winfo_ismapped()))
        for widget in widgets(root):
            if widget.winfo_class() == 'TLabel' and widget.cget('textvariable'):
                value = root.getvar(widget.cget('textvariable'))
                if 'MiB/s' in value:
                    transfers.append(value)
                    if cancel and not stopped:
                        stopped = True
                        next(w for w in widgets(root) if w.winfo_class() == 'TButton'
                             and w.cget('text') == 'Cancel').invoke()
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
    # Preserve the real visible review screen for at least one original
    # five-second QEMU framebuffer capture before native widget automation.
    root.after(7000, start)
    timer = root.after(360000, root.quit)
    try:
        # Inject only the real window handle for UI automation. No filesystem,
        # checksum, GPT validation or installer worker behavior is mocked.
        with patch('tkinter.Tk', return_value=root):
            installer.launch_installer(str(source), str(destination), expected, output_root=output_root)
        root.after_cancel(timer)
        assert not errors and seen and any(mapped), (errors, seen, mapped)
        if expected_status == 'GPT and SHA-256 matched.':
            assert transfers, 'No measured speed/ETA displayed'
        return seen[-1]
    finally:
        root.destroy()

deployed_root=home/'.local/share/jr-installer'
assert deployed_root.is_dir()
exercise(home/'invalid.txt', 'extension')
assert not (home/'invalid.txt').exists()
output=deployed_root/'installed.img'
assert source.stat().st_size > 2 * 1024**3
exercise(output, 'Cancelled.', output_root=deployed_root, cancel=True)
assert not output.exists() and not list(deployed_root.glob('.jr-install-*'))
exercise(output, 'GPT and SHA-256 matched.', output_root=deployed_root)
report = inspect_image(output)
assert report['sha256'] == expected
exercise(output, 'already exists', output_root=deployed_root)
assert inspect_image(output)['sha256'] == expected
assert not list(deployed_root.glob('.jr-install-*'))
(home/'installer-result.json').write_text(json.dumps({
    'native_gui':True,'review_gate':True,'invalid_extension_rejected':True,
    'existing_destination_rejected':True,'actual_candidate_copied':True,
    'deployed_large_image_copy_qualified':True,
    'gui_cancellation_and_retry':True,'speed_and_eta_displayed':True,
    'installer_process_rss_kib_max':max(rss_samples),
    'sha256':expected,'size_bytes':output.stat().st_size,
    'scope':'Deployed persistent regular-file virtual-disk installation above 2 GiB. Physical installation remains withheld.'
},indent=2)+'\n')
print('JR_LIVE_INSTALLER_GUI_PASSED', flush=True)
