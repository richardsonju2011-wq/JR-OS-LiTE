"""Store lifecycle unit contracts; actual package transactions require VM CI."""
import subprocess
import unittest
import os
import tkinter as tk
from pathlib import Path
import tempfile
from unittest.mock import patch
import app_center_lifecycle as lifecycle
import repository_refresh as refresh

class LifecycleTests(unittest.TestCase):
    def test_launch_hint_needs_nonempty_package_metadata_not_delta_or_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)
            self.assertFalse(refresh.catalog_metadata_present(path))
            (path/'repo_Packages.diff_Index').write_text('delta')
            (path/'lock').write_text('not metadata')
            (path/'repo_Packages.lz4').touch()
            self.assertFalse(refresh.catalog_metadata_present(path))
            (path/'repo_Packages.lz4').write_bytes(b'actual-list-placeholder-for-path-contract')
            self.assertTrue(refresh.catalog_metadata_present(path))
    def test_missing_or_installed_only_catalog_requires_refresh(self):
        for output,expected in [('Candidate: (none)\n',False),
                ('Candidate: 1.0\n 100 /var/lib/dpkg/status\n',False),
                ('Candidate: 1.0\n 500 http://deb.debian.org/debian trixie/main Packages\n',True)]:
            with patch.object(refresh.subprocess,'run',return_value=subprocess.CompletedProcess([],0,stdout=output)):
                self.assertEqual(refresh.catalog_available(),expected)

    def test_quit_requires_explicit_empty_packagekit_transaction_array(self):
        for output in ('(@ao [],)','([],)', '( [], )', '( [objectpath "/123"], )',
                       '(["unexpected"],)', 'garbled', ''):
            with self.subTest(output=output),patch.object(lifecycle.subprocess,'run',
                    return_value=subprocess.CompletedProcess([],0,stdout=output)):
                if output in ('garbled',''):
                    with self.assertRaises(RuntimeError):lifecycle.packagekit_idle()
                else:
                    self.assertEqual(lifecycle.packagekit_idle(),output in ('(@ao [],)','([],)', '( [], )'))

    def test_daemon_failure_never_means_safe_to_quit(self):
        with patch.object(lifecycle.subprocess,'run',side_effect=subprocess.CalledProcessError(1,['gdbus'])):
            with self.assertRaises(subprocess.CalledProcessError):lifecycle.packagekit_idle()

    def test_class_based_window_tracking_avoids_title_and_hostname_assumptions(self):
        values=iter(['_NET_CLIENT_LIST = 0x1, 0x2, 0x3',
                     'WM_CLASS = "ordinary", "Terminal"',
                     'WM_CLASS = "gnome-software", "Gnome-software"',
                     'WM_CLASS = "org.gnome.Software", "org.gnome.Software"'])
        with patch.object(lifecycle.subprocess,'run',side_effect=lambda *args,**kwargs:
                 subprocess.CompletedProcess(args,0,stdout=next(values))):
            self.assertEqual(lifecycle.store_windows(),['0x2','0x3'])

class NativeShutdownTests(unittest.TestCase):
    def run_shutdown(self,owner_statuses,request_statuses,idle_states):
        from unittest.mock import Mock
        owner=Mock();owner.poll.side_effect=owner_statuses
        request=Mock();request.poll.side_effect=request_statuses
        clock=[0]
        def sleep(seconds):clock[0]+=seconds
        with patch.object(lifecycle.time,'sleep',side_effect=sleep),patch.object(lifecycle.time,'monotonic',side_effect=lambda:clock[0]),patch.object(lifecycle,'store_windows',side_effect=[['0x1']]+[[]]*8) as windows,patch.object(lifecycle,'packagekit_idle',side_effect=idle_states) as idle,patch.object(lifecycle.subprocess,'Popen',return_value=request) as launch:
            result=lifecycle.watch_store(owner)
            launch.assert_called_once_with(['/usr/bin/gnome-software','--quit'])
            owner.wait.assert_not_called();request.wait.assert_not_called()
            self.assertGreaterEqual(clock[0],2)
            return result,idle.call_count,windows.call_count

    def test_slow_native_owner_reaped_without_timeout_or_packagekit_reactivation(self):
        # A native child taking over 20 seconds after successful Quit used to
        # throw TimeoutExpired and leave a blocking Tk dialog and zombie.
        result,calls,windows=self.run_shutdown([None]*25+[0],[0]*26,[True,True])
        self.assertEqual((result,calls,windows),(0,2,5))

    def test_busy_transaction_resets_idle_observations_before_one_native_quit(self):
        result,calls,windows=self.run_shutdown([0],[0],[True,False,True,True])
        self.assertEqual((result,calls,windows),(0,4,7))

    def test_both_children_must_exit_and_native_failures_are_not_success(self):
        self.assertEqual(self.run_shutdown([0,0],[None,0],[True,True])[0],0)
        for owner,request in [([1],[0]),([None],[1])]:
            with self.assertRaises(RuntimeError):self.run_shutdown(owner,request,[True,True])

    def test_window_probe_timeout_is_unknown_and_resets_close_observations(self):
        from unittest.mock import Mock
        owner=Mock();owner.poll.return_value=0;request=Mock();request.poll.return_value=0
        clock=[0]
        def sleep(seconds):clock[0]+=seconds
        snapshots=iter([['0x1'],[],[],[],subprocess.TimeoutExpired(['xprop'],.5),['0x1'],[],[],[],[]])
        def windows():
            value=next(snapshots)
            if isinstance(value,Exception):raise value
            return value
        with patch.object(lifecycle.time,'sleep',side_effect=sleep),patch.object(lifecycle.time,'monotonic',side_effect=lambda:clock[0]),patch.object(lifecycle,'store_windows',side_effect=windows),patch.object(lifecycle,'packagekit_idle',return_value=True) as idle,patch.object(lifecycle.subprocess,'Popen',return_value=request) as launch:
            self.assertEqual(lifecycle.watch_store(owner),0)
            self.assertEqual(idle.call_count,3)
            launch.assert_called_once_with(['/usr/bin/gnome-software','--quit'])

    def test_unknown_transaction_state_never_launches_quit(self):
        from unittest.mock import Mock
        owner=Mock();clock=[0]
        def sleep(seconds):clock[0]+=seconds
        with patch.object(lifecycle.time,'sleep',side_effect=sleep),patch.object(lifecycle.time,'monotonic',side_effect=lambda:clock[0]),patch.object(lifecycle,'store_windows',side_effect=[['0x1'],[],[],[]]),patch.object(lifecycle,'packagekit_idle',side_effect=RuntimeError('unknown')),patch.object(lifecycle.subprocess,'Popen') as launch:
            with self.assertRaisesRegex(RuntimeError,'unknown'):lifecycle.watch_store(owner)
            launch.assert_not_called()

@unittest.skipUnless(os.environ.get('JR_TEST_GUI')=='1','native Tk opt-in')
class RefreshGuiTests(unittest.TestCase):
    def test_backend_cancelled_result_preserves_retry_without_claiming_success(self):
        root=tk.Tk()
        try:
            dialog=refresh.RepositoryRefresh(root);dialog.running=True
            dialog.messages.put(('cancelled',None));dialog.poll()
            self.assertFalse(dialog.running);self.assertFalse(dialog.success)
            self.assertEqual(dialog.outcome,'cancelled')
            self.assertNotIn('disabled',dialog.retry.state())
            self.assertIn('cancelled safely',dialog.status.get())
        finally:root.destroy()

    def test_cancel_obeys_actual_backend_allow_cancel_flag(self):
        from unittest.mock import Mock
        root=tk.Tk()
        try:
            dialog=refresh.RepositoryRefresh(root)
            # No event loop / backend is started: test the real GUI guard only.
            token=Mock();dialog.cancellable=token;dialog.running=True
            dialog.allow_cancel=False;dialog.close();token.cancel.assert_not_called()
            self.assertIn('cannot safely cancel',dialog.status.get())
            dialog.allow_cancel=True;dialog.close();token.cancel.assert_called_once()
            self.assertIn('Cancellation requested',dialog.status.get())
        finally:root.destroy()

if __name__=='__main__':unittest.main(verbosity=2)
