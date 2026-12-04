"""Store lifecycle unit contracts; actual package transactions require VM CI."""
import subprocess
import unittest
from unittest.mock import patch
import app_center_lifecycle as lifecycle

class LifecycleTests(unittest.TestCase):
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

if __name__=='__main__':unittest.main(verbosity=2)
