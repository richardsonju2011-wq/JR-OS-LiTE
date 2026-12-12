"""Preserve the qualified file copier when native live installer is absent."""
import unittest
from unittest.mock import Mock,patch
import shell

class LiveRoutesTests(unittest.TestCase):
    def test_live_buttons_launch_actual_native_components(self):
        ui=Mock()
        with patch.object(shell,'Path') as path:
            path.return_value.is_file.return_value=True
            shell.Shell.welcome(ui)
            ui.spawn.assert_called_once_with(['python3','-s','-E','-B','/usr/share/jr-installer/welcome.py'])
            ui.reset_mock();shell.Shell.install(ui)
            ui.spawn.assert_called_once_with(['/usr/bin/pkexec','/usr/bin/calamares'])
            ui.controls.assert_not_called()
    def test_non_live_session_keeps_existing_image_file_installer(self):
        ui=Mock()
        with patch.object(shell,'Path') as path:
            path.return_value.is_file.return_value=False
            shell.Shell.install(ui)
            ui.controls.assert_called_once_with('Home')
            ui.controls.return_value.install.assert_called_once()
            ui.spawn.assert_not_called()
if __name__=='__main__':unittest.main()
