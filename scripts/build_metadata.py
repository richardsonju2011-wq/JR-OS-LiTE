"""Single release identity and deterministic fingerprint of installed JR components."""
import hashlib
from pathlib import Path

BUILD = '020'


def label(directory=None):
    directory = Path(directory) if directory else Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for name in ('build_metadata.py', 'desktop_mode.py', 'shell.py', 'desktop.py', 'android_emulator.py',
                 'android_runtime.py', 'android_apps.py', 'installer.py', 'inspect_image.py'):
        digest.update(name.encode('ascii') + b'\0')
        digest.update((directory/name).read_bytes().replace(b'\r\n', b'\n'))
    return f'Build {BUILD} development | source {digest.hexdigest()[:12]}'
