"""Setup/policy regressions; mocked authorization is NOT runtime qualification."""
import json
import os
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

import first_setup as setup
import package_policy as policy


class PreferenceTests(unittest.TestCase):
    def test_atomic_persistence_and_invalid_records(self):
        with tempfile.TemporaryDirectory() as directory:
            home=Path(directory)
            values=setup.Preferences('gnome','later',False,'maximum')
            setup.save_preferences(values,complete=True,home=home)
            self.assertEqual(setup.read_preferences(home),(values,True))
            record=setup.preference_path(home).read_text()
            self.assertNotIn('password',record)
            self.assertEqual(list(setup.preference_path(home).parent.glob('.setup-*')),[])
            for invalid in ('[]','{}','null','x'*32769,
                            json.dumps({'preferences':{'automatic_login':'false'}})):
                setup.preference_path(home).write_text(invalid)
                self.assertFalse(setup.read_preferences(home)[1])

    def test_only_supported_preferences_and_existing_browser(self):
        for field,value in [('desktop','fake'),('browser','shell;command'),
                            ('automatic_login',1),('updates','automatic'),('performance','unsafe')]:
            with self.assertRaises(ValueError):setup.Preferences(**{field:value}).validate()
        with tempfile.TemporaryDirectory() as directory:
            apps=Path(directory)
            self.assertTrue(setup.browser_installed('later',apps))
            self.assertFalse(setup.browser_installed('firefox',apps))
            (apps/'firefox-esr.desktop').touch()
            self.assertTrue(setup.browser_installed('firefox',apps))

    def test_compatibility_pins_reject_uninventoried_or_injected_versions(self):
        versions={'systemd':'257.13-1~deb13u1','libsystemd-shared':'257.13-1~deb13u1'}
        text=policy.render_preferences(versions)
        self.assertIn('Package: systemd:any\nPin: version 257.13-1~deb13u1\nPin-Priority: 1001',text)
        self.assertIn('Pin-Priority: -1',text)
        for bad in ({},{'systemd':'1'},dict(versions,systemd='1\nPin-Priority: 1002'),
                    dict(versions,untrusted='1')):
            with self.assertRaises(ValueError):policy.render_preferences(bad)


@unittest.skipUnless(os.name=='posix','Linux AccountsService backend contracts')
class BackendContractTests(unittest.TestCase):
    def test_authorization_readback_and_partial_failure(self):
        # These mocks verify fail-closed plumbing only, not PAM/Polkit behavior.
        for authorized in (False,True):
            with self.subTest(authorized=authorized),tempfile.TemporaryDirectory() as directory:
                home=Path(directory);values=setup.Preferences(automatic_login=True)
                states=iter(['<false>', '<true>' if authorized else '<false>'])
                def prop(name):return '<int32 0>' if name=='PasswordMode' else next(states)
                with patch.object(setup.os,'getuid',return_value=1000), \
                     patch.object(setup,'verify_installed_policy'), \
                     patch.object(setup,'account_property',side_effect=prop), \
                     patch.object(setup,'command',return_value='') as command:
                    if authorized:setup.apply_preferences(values,home)
                    else:
                        with self.assertRaisesRegex(RuntimeError,'not applied'):setup.apply_preferences(values,home)
                records=[call.args[0] for call in command.call_args_list]
                auth=next(args for args in records if 'org.freedesktop.Accounts.User.SetAutomaticLogin' in args)
                self.assertIn('--interactive',auth)
                self.assertEqual(auth[auth.index('--timeout')+1],'120')
                request=next(call for call in command.call_args_list if call.args[0] is auth)
                self.assertEqual(request.kwargs['timeout'],150)
                self.assertEqual(auth[-1],'true')
                self.assertEqual(setup.read_preferences(home),(values,authorized))
                self.assertEqual((home/'.config/autostart/jr-first-setup.desktop').exists(),authorized)

    def test_passwordless_account_cannot_complete(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(setup.os,'getuid',return_value=1000), \
             patch.object(setup,'verify_installed_policy'), \
             patch.object(setup,'account_property',return_value='<int32 2>'):
            with self.assertRaisesRegex(RuntimeError,'account password'):
                setup.apply_preferences(setup.Preferences(),Path(directory))
            self.assertFalse(setup.preference_path(Path(directory)).exists())


@unittest.skipUnless(os.environ.get('JR_TEST_GUI')=='1','native Tk opt-in')
class WizardGuiTests(unittest.TestCase):
    def test_actual_pages_and_genuine_preview_decoding(self):
        with tempfile.TemporaryDirectory() as directory:
            root=tk.Tk()
            try:
                wizard=setup.SetupWizard(root,Path(directory));root.update()
                for index in range(6):
                    wizard.show(index);root.update()
                    self.assertIn(setup.SetupWizard.TITLES[index],wizard.heading.cget('text'))
                    if index==1:self.assertEqual(len(wizard.previews),2)
                wizard.show(2);wizard.browser.set('firefox')
                with patch.object(setup,'browser_installed',return_value=False):wizard.advance()
                self.assertEqual(wizard.index,2)
                self.assertIn('Install',wizard.status.get())
                self.assertFalse(setup.preference_path(Path(directory)).exists())
            finally:root.destroy()


if __name__=='__main__':unittest.main(verbosity=2)
