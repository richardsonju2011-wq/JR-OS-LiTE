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
