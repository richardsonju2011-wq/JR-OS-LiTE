import configparser
from pathlib import Path
import tempfile
import unittest
import os
import tkinter as tk
from unittest.mock import patch
import desktop_mode
from desktop_mode import remember, selected

class ModeTests(unittest.TestCase):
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
