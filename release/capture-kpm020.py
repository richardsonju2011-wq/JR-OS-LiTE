"""Private QEMU diagnostic: bounded read-only native helper replies.

No command arguments/input, authentication messages or unrelated bus traffic
are monitored. No bus, Polkit or installer settings are changed.
"""
import ast
from pathlib import Path
import re
import subprocess
import threading


def drain(source, destination, limit=65536):
    remaining = limit
    while block := source.read(4096):
        if remaining:
            selected = block[:remaining]
            destination.write(selected)
            remaining -= len(selected)


class Capture:
    def __enter__(self):
        assert Path('/etc/jr-test-installer-full').is_file()
        assert subprocess.check_output(['systemd-detect-virt'], text=True).strip() == 'qemu'
        owner = ast.literal_eval(subprocess.check_output(['gdbus', 'call', '--system',
            '--dest', 'org.freedesktop.DBus', '--object-path', '/org/freedesktop/DBus',
            '--method', 'org.freedesktop.DBus.GetNameOwner',
            'org.kde.kpmcore.helperinterface'], text=True, timeout=15))[0]
        assert re.fullmatch(r':\d+\.\d+', owner), 'Unexpected native helper bus identity'
        self.path = Path('/run/jr-kpm-native-replies.log')
        self.output = self.path.open('xb')
        self.process = subprocess.Popen(['/usr/bin/dbus-monitor', '--system',
            "type='method_return',sender='" + owner + "'"], stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT)
        self.thread = threading.Thread(target=drain, args=(self.process.stdout, self.output), daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *unused):
        self.process.terminate()  # Only this read-only monitor, never the installer/helper.
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=5)
        self.thread.join(timeout=5)
        assert not self.thread.is_alive(), 'Native diagnostic reader did not exit'
        self.output.close()
        print('JR_KPM_NATIVE_HELPER_REPLIES_BEGIN', flush=True)
        print(self.path.read_text(errors='replace'), flush=True)
        print('JR_KPM_NATIVE_HELPER_REPLIES_END', flush=True)
