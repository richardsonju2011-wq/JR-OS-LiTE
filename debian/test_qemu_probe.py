"""Linux probe cleanup regression; no VM, login or physical devices required."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from qemu_probe import run


@unittest.skipUnless(os.name == 'posix', 'POSIX process-group contract')
class ProbeTests(unittest.TestCase):
    def test_input_stays_on_stdin(self):
        result = run([sys.executable, '-c', 'import sys;print(sys.stdin.read())'],
                     input_data='disposable-secret')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), 'disposable-secret')
        self.assertNotIn('disposable-secret', result.args)

    def test_timeout_terminates_descendant_holding_capture_pipe(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / 'child.pid'
            source = ('import subprocess,sys,time;'
                      'p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"]);'
                      'open(sys.argv[1],"w").write(str(p.pid));time.sleep(60)')
            with self.assertRaises(subprocess.TimeoutExpired):
                run([sys.executable, '-c', source, str(marker)], timeout=2)
            child = Path('/proc') / marker.read_text()
            end = time.monotonic() + 3
            while child.exists() and time.monotonic() < end:
                try:
                    if (child / 'stat').read_text().rsplit(')', 1)[1].split()[0] == 'Z':
                        break
                except (FileNotFoundError, ProcessLookupError):
                    # A task may be reaped between opening /proc/PID/stat and
                    # reading it: procfs can return ESRCH as well as ENOENT.
                    # Neither means a live descendant survived cleanup.
                    break
                time.sleep(.05)
            else:
                self.assertFalse(child.exists(), 'Probe descendant survived timeout cleanup')


if __name__ == '__main__':
    unittest.main(verbosity=2)
