import configparser
from pathlib import Path
import tempfile
import unittest
import os
import tkinter as tk
from unittest.mock import patch
from types import SimpleNamespace
import desktop_mode
from desktop_mode import remember, selected

class ModeTests(unittest.TestCase):
    def test_native_own_user_preference_verified_before_local_commit(self):
        calls=[]
        def native(args,**kwargs):
            calls.append(args)
            values={'Session':'jr-wayland','XSession':'jr-wayland','SessionType':'wayland'}
            answer="(<'"+values[args[-1]]+"'>,)" if 'org.freedesktop.DBus.Properties.Get' in args else '()'
            return SimpleNamespace(returncode=0,stdout=answer,stderr='')
        with patch.object(desktop_mode.WAYLAND_ENTRY.__class__,'is_file',return_value=True),patch.object(desktop_mode.os,'name','posix'),patch.object(desktop_mode.os,'getuid',return_value=1000,create=True),patch.object(desktop_mode.subprocess,'run',side_effect=native),patch.object(desktop_mode,'remember') as saved:
            desktop_mode.save_login_selection('gnome')
            saved.assert_called_once_with('gnome',None,session='jr-wayland')
        self.assertEqual(len(calls),6)
        self.assertTrue(all('/org/freedesktop/Accounts/User1000' in c for c in calls))
        self.assertTrue(all(c[0]=='/usr/bin/gdbus' for c in calls))
    def test_native_denial_never_reports_saved_or_logs_out(self):
        with patch.object(desktop_mode.WAYLAND_ENTRY.__class__,'is_file',return_value=True),patch.object(desktop_mode.os,'name','posix'),patch.object(desktop_mode.os,'getuid',return_value=1000,create=True),patch.object(desktop_mode.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='Not authorized')),patch.object(desktop_mode,'remember') as saved:
            with self.assertRaisesRegex(RuntimeError,'Not authorized'):desktop_mode.save_login_selection('lite')
            saved.assert_not_called()
    def test_native_wrong_readback_does_not_commit_local_preferences(self):
        with patch.object(desktop_mode.WAYLAND_ENTRY.__class__,'is_file',return_value=True),patch.object(desktop_mode.os,'name','posix'),patch.object(desktop_mode.os,'getuid',return_value=1000,create=True),patch.object(desktop_mode.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout="(<'wrong'>,)",stderr='')),patch.object(desktop_mode,'remember') as saved:
            with self.assertRaisesRegex(RuntimeError,'did not persist'):desktop_mode.save_login_selection('gnome')
            saved.assert_not_called()
    def test_root_cannot_choose_another_account(self):
        with patch.object(desktop_mode.WAYLAND_ENTRY.__class__,'is_file',return_value=True),patch.object(desktop_mode.os,'name','posix'),patch.object(desktop_mode.os,'getuid',return_value=0,create=True),patch.object(desktop_mode.subprocess,'run') as native:
            with self.assertRaisesRegex(RuntimeError,'signed-in JR user'):desktop_mode.save_login_selection('gnome')
            native.assert_not_called()
    def test_real_wayland_entry_keeps_new_account_chooser_first(self):
        source=(Path(__file__).resolve().parents[1]/'debian/build-rootfs.sh').read_text()
        self.assertIn('/usr/share/wayland-sessions/jr-wayland.desktop',source)
        self.assertLess('jr-os-lite','jr-wayland')
    def test_modes_share_home_and_persist_without_launching(self):
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder); (home/'Documents').mkdir(); data=home/'Documents/shared.txt';data.write_text('shared')
            self.assertIsNone(selected(home))
            for mode in ('lite','gnome','lite'):
                remember(mode,home)
                self.assertEqual(selected(home),mode)
                self.assertEqual(data.read_text(),'shared')
            with self.assertRaises(ValueError):remember('invalid',home)
    def test_existing_login_preferences_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder); (home/'.dmrc').write_text('[Desktop]\nLanguage=en_US.UTF-8\n')
            remember('lite',home)
            config=configparser.ConfigParser();config.read(home/'.dmrc')
            self.assertEqual(config['Desktop']['Language'],'en_US.UTF-8')
            self.assertEqual(config['Desktop']['Session'],'jr-os-lite','Next login must pass through the JR selector')
            (home/'.dmrc').write_text('[Desktop]\nSession=jr-os-lite\n')
            self.assertEqual(selected(home),'lite','Display-manager rewrite lost preference')
            remember('gnome',home,session='jr-wayland')
            self.assertEqual(selected(home),'gnome')
@unittest.skipUnless(os.environ.get('JR_TEST_GUI')=='1','native GUI qualification is opt-in')
class ModeGuiTests(unittest.TestCase):
    def test_first_use_and_remembered_login_choice(self):
        with tempfile.TemporaryDirectory() as directory:
            home=Path(directory)
            for wanted in ('gnome','lite'):
                window=tk.Tk()
                def click():
                    candidates=[w for w in window.winfo_children() if isinstance(w,tk.Button)]
                    button=next(w for w in candidates if ('GNOME' in w.cget('text'))==(wanted=='gnome'))
                    button.invoke()
                window.after(100,click)
                with patch('desktop_mode.tk.Tk',return_value=window),patch('desktop_mode.Path.home',return_value=home),patch('desktop_mode.subprocess.Popen',side_effect=AssertionError('Selector started a desktop')):
                    result=desktop_mode.choose(first=not (home/'.dmrc').exists())
                self.assertEqual(result,wanted)
                self.assertEqual(selected(home),wanted)

if __name__=='__main__':unittest.main(verbosity=2)
