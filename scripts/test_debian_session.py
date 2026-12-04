"""Unit-test session lifetime with controlled process fixtures, not real OS boot."""
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import unittest

@unittest.skipUnless(os.name=='posix','requires POSIX shell/process groups')
class SessionTests(unittest.TestCase):
    def exercise(self, terminate=False):
        with tempfile.TemporaryDirectory() as directory:
            state=Path(directory)
            programs={
              'openbox-session':'''#!/bin/sh
trap 'touch "$JR_TEST_STATE/wm-exited"; exit 0' TERM INT
touch "$JR_TEST_STATE/wm-ready"
while [ ! -f "$JR_TEST_STATE/stop-wm" ]; do sleep 0.05; done
touch "$JR_TEST_STATE/wm-exited"
''',
              'systemctl':'''#!/bin/sh
case "$*" in
  *"start --wait"*) while [ ! -f "$JR_TEST_STATE/restart" ]; do sleep 0.05; done ;;
  *"stop jr-desktop.service"*) touch "$JR_TEST_STATE/app-stopped" ;;
esac
exit 0
'''}
            for name in ('lxpolkit','xss-lock'):
                programs[name]='''#!/bin/sh
trap 'touch "$JR_TEST_STATE/'''+name+'''-exited"; exit 0' TERM INT
touch "$JR_TEST_STATE/'''+name+'''-ready"
while :; do sleep 0.05; done
'''
            # Never launch a host lock screen from this controlled fixture.
            programs['i3lock']='#!/bin/sh\nexit 1\n'
            for name,content in programs.items():
                path=state/name;path.write_text(content);path.chmod(0o755)
            env=dict(os.environ,PATH=str(state)+os.pathsep+os.environ['PATH'],JR_TEST_STATE=str(state))
            session=Path(__file__).resolve().parents[1]/'debian/jr-debian-session'
            process=subprocess.Popen(['sh',str(session)],env=env,start_new_session=True,
                                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                deadline=time.monotonic()+5
                while not (state/'wm-ready').exists() and time.monotonic()<deadline: time.sleep(0.02)
                self.assertTrue((state/'wm-ready').exists())
                for name in ('lxpolkit','xss-lock'):
                    while not (state/(name+'-ready')).exists() and time.monotonic()<deadline: time.sleep(.02)
                    self.assertTrue((state/(name+'-ready')).exists())
                (state/'restart').touch()
                time.sleep(0.25)
                self.assertIsNone(process.poll(),'App restart ended the login session')
                if terminate: process.send_signal(signal.SIGTERM)
                else: (state/'stop-wm').touch()
                output=process.communicate(timeout=5)
                self.assertEqual(process.returncode,0,output)
                self.assertTrue((state/'app-stopped').exists())
                self.assertTrue((state/'wm-exited').exists())
                for name in ('lxpolkit','xss-lock'):
                    self.assertTrue((state/(name+'-exited')).exists(),'Session left '+name+' running')
            finally:
                try: os.killpg(process.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                if process.poll() is None: process.communicate(timeout=5)
    def test_app_restart_preserves_session_until_window_manager_exits(self): self.exercise()
    def test_session_signal_cleans_up_app_and_window_manager(self): self.exercise(terminate=True)

if __name__=='__main__':unittest.main(verbosity=2)
