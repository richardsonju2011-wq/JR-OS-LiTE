"""Real Tk responsiveness tests with deliberately blocked OS-probe fixtures."""
import os
from pathlib import Path
from threading import Event, get_ident
import tempfile
import time
import tkinter as tk
import unittest
from unittest.mock import patch
from shell import Shell

@unittest.skipUnless(os.environ.get('JR_TEST_GUI')=='1','native Tk opt-in')
class StatusResponsivenessTests(unittest.TestCase):
    def pump(self,root,predicate,seconds=1):
        end=time.monotonic()+seconds
        while not predicate() and time.monotonic()<end:
            root.update();time.sleep(.002)
        self.assertTrue(predicate())

    def test_slow_probe_keeps_gui_responsive_and_never_overlaps(self):
        entered=Event();release=Event();threads=[];changes=[];heartbeat=[]
        main=get_ident()
        def probe():
            threads.append(get_ident());entered.set()
            if not release.wait(2):raise RuntimeError('fixture release timed out')
            return 'fixture link','fixture battery','fixture volume',[]
        with tempfile.TemporaryDirectory() as directory, \
             patch('shell.Path.home',return_value=Path(directory)), \
             patch('shell.collect_status',side_effect=probe) as query:
            root=tk.Tk()
            try:
                shell=Shell(root)
                self.assertTrue(entered.wait(.5))
                shell.indicators.trace_add('write',lambda *args:changes.append(get_ident()))
                root.after(30,lambda:heartbeat.append(True))
                self.pump(root,lambda:bool(heartbeat),seconds=.4)
                self.assertTrue(shell._status_pending)
                shell.tick();shell.tick()
                self.assertEqual(query.call_count,1,'Overlapping worker queries')
                self.assertNotEqual(threads,[main])
                release.set();self.pump(root,lambda:not shell._status_pending)
                self.assertIn('fixture link',shell.indicators.get())
                self.assertEqual(changes,[main],'Worker touched Tk state')
            finally:release.set();root.destroy()

    def test_probe_error_preserves_ui_and_existing_taskbar_state(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch('shell.Path.home',return_value=Path(directory)), \
             patch('shell.collect_status',side_effect=OSError('fixture unavailable')):
            root=tk.Tk()
            try:
                shell=Shell(root);shell.windows=[('0x1','Retained title')]
                self.pump(root,lambda:not shell._status_pending)
                self.assertEqual(shell.windows,[('0x1','Retained title')])
                self.assertTrue(any('fixture unavailable' in note for note in shell.notes))
                self.assertTrue(root.winfo_exists())
            finally:root.destroy()

if __name__=='__main__':unittest.main(verbosity=2)
