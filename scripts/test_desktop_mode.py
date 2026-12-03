import configparser
from pathlib import Path
import tempfile
import unittest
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
            (home/'.dmrc').write_text('[Desktop]\nSession=jr-os-lite\n')
            self.assertEqual(selected(home),'lite','Display-manager rewrite lost preference')
if __name__=='__main__':unittest.main(verbosity=2)
