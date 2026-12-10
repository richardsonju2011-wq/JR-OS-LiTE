"""Compare notification bindings in a disposable copy; never edit the product."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import sys

source, destination, output = map(Path, sys.argv[1:4])
profile = sys.argv[4]
if profile not in ('baseline', 'ctypes'):
    raise ValueError('Unknown notification-context profile')
original = source.read_bytes()
if source.resolve() == destination.resolve() or destination.read_bytes() != original:
    raise ValueError('Expected a separate unchanged source copy')
text = original.decode('utf-8').replace('\r\n', '\n')
updated = text
if profile == 'ctypes':
    replacements = {
        '            from gi.repository import GLib\n': '''            import ctypes
            glib = ctypes.CDLL('libglib-2.0.so.0')
            glib.g_main_context_default.argtypes = []
            glib.g_main_context_default.restype = ctypes.c_void_p
            glib.g_main_context_pending.argtypes = [ctypes.c_void_p]
            glib.g_main_context_pending.restype = ctypes.c_int
            glib.g_main_context_iteration.argtypes = [ctypes.c_void_p, ctypes.c_int]
            glib.g_main_context_iteration.restype = ctypes.c_int
''',
        '            context=GLib.MainContext.default()\n': '''            # Borrow the global default context; GLib owns it. The dispatch
            # closure retains the library handle for the context's lifetime.
            context=glib.g_main_context_default()
            if not context: raise RuntimeError('GLib default context unavailable')
''',
        '                    if not context.pending(): break\n':
            '                    if not glib.g_main_context_pending(context): break\n',
        '                    context.iteration(False)\n':
            '                    glib.g_main_context_iteration(context,0)\n',
    }
    for needle, replacement in replacements.items():
        if updated.count(needle) != 1:
            raise ValueError('Notification implementation changed; review the trial')
        updated = updated.replace(needle, replacement)
ast.parse(updated)
destination.write_text(updated, encoding='utf-8', newline='\n')
with (output/'fixture.patch').open('x',encoding='utf-8',newline='\n') as stream:
    stream.write(''.join(difflib.unified_diff(text.splitlines(True), updated.splitlines(True),
        fromfile='product-shell', tofile='disposable-'+profile+'-shell')))
record = {
    'profile':profile,
    'original_shell_sha256':hashlib.sha256(original).hexdigest(),
    'trial_shell_sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),
    'other_modules_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(destination.parent.glob('*.py')) if p != destination},
    'scope':'Native Linux/Xvfb component comparison, not a full OS or authentication test. Existing real D-Bus notification/UI tests remain unchanged. Production source/rootfs unchanged; no Android runtime modification.'
}
with (output/'fixture-provenance.json').open('x',encoding='utf-8',newline='\n') as stream:
    json.dump(record,stream,indent=2);stream.write('\n')
