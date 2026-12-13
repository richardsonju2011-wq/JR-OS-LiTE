"""Build-time installer configuration security contracts, not disk installs."""
import importlib.util,json,tempfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('jr_calamares',ROOT/'release/configure-calamares.py')
profile=importlib.util.module_from_spec(spec);spec.loader.exec_module(profile)

class CalamaresProfileTests(unittest.TestCase):
    def test_offline_grub_inputs_fail_closed_without_relaxing_probing_guard(self):
        spec=importlib.util.spec_from_file_location('offline_grub',ROOT/'release/check-offline-bootloader020.py')
        helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.tree(root);profile.configure(root)
            with self.assertRaisesRegex(ValueError,'Missing offline bootloader input'):
                helper.check_files(root,False)
            for name in ('usr/sbin/grub-install','usr/sbin/grub-mkconfig',
                         'usr/lib/grub/i386-pc/modinfo.sh','usr/lib/grub/x86_64-efi/modinfo.sh'):
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture only')
            self.assertEqual(helper.check_files(root,False),'i386-pc')
            self.assertEqual(helper.check_files(root,True),'x86_64-efi')
            (root/'etc/default/grub.d/99-jr-no-prober.cfg').write_text('GRUB_DISABLE_OS_PROBER=false\n')
            with self.assertRaisesRegex(ValueError,'probing protection differs'):
                helper.check_files(root,False)
    def tree(self,root,active='auth_admin'):
        for name in ['usr/bin','usr/sbin','usr/lib/x86_64-linux-gnu/calamares/modules','usr/share/polkit-1/actions','usr/share/applications']:
            (root/name).mkdir(parents=True,exist_ok=True)
        (root/'usr/bin/calamares').write_text('fixture only; never executed')
        (root/'usr/bin/dbus-launch').write_text('fixture only; never executed')
        for name in ('mke2fs','e2fsck','resize2fs','mkfs.fat','fsck.fat'):
            (root/'usr/sbin'/name).write_text('fixture only; never executed')
        (root/'usr/share/applications/jr-welcome.desktop').write_text('original JR launcher')
        (root/'usr/share/polkit-1/actions/com.github.calamares.calamares.policy').write_text('<policyconfig><action id="com.github.calamares.calamares.pkexec.run"><defaults><allow_any>no</allow_any><allow_inactive>no</allow_inactive><allow_active>'+active+'</allow_active></defaults><annotate key="org.freedesktop.policykit.exec.path">/usr/bin/calamares</annotate></action></policyconfig>')
    def test_native_authentication_and_confirmation_are_required(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.tree(root)
            result=profile.configure(root)
            self.assertFalse(result['virtual_install_qualified'])
            settings=json.loads((root/'etc/calamares/settings.conf').read_text())
            self.assertTrue(settings['prompt-install'])
            self.assertEqual(settings['modules-search'][0],'/etc/calamares/modules')
            branding=json.loads((root/'etc/calamares/branding/jr/branding.desc').read_text())
            self.assertEqual(branding['slideshow'],['jr.svg'])
            for asset in list(branding['images'].values())+branding['slideshow']:
                self.assertTrue((root/'etc/calamares/branding/jr'/asset).is_file())
            self.assertEqual(branding['uploadServer']['type'],'none')
            self.assertIn('SidebarBackground',branding['style'])
            jobs=settings['sequence'][1]['exec']
            self.assertNotIn('dpkg-unsafe-io',jobs);self.assertNotIn('hwclock',jobs)
            self.assertLess(jobs.index('bootloader-config'),jobs.index('grubcfg'))
            self.assertIn('bootloader',jobs)
            hook=json.loads((root/'etc/calamares/modules/bootloader-config/module.desc').read_text())
            self.assertEqual(hook['command'],'/usr/lib/jr-installer/check-offline-bootloader020')
            self.assertNotIn('calamares-bootloader-config',hook['command'])
            wrapper=(root/'usr/lib/jr-installer/grub-install').read_text()
            self.assertIn('args+=(--no-nvram)',wrapper)
            self.assertNotIn('--removable',wrapper)
            self.assertTrue(json.loads((root/'etc/calamares/modules/bootloader.conf').read_text())['installEFIFallback'])
            self.assertIn('--force) continue',wrapper)
            self.assertEqual((root/'usr/share/jr-installer/upstream-jr-welcome.desktop').read_text(),'original JR launcher')
            packages=json.loads((root/'etc/calamares/modules/packages.conf').read_text())
            # Native APT fails100 on absent live-config names in this minimal
            # image. Remove the actual installed live hooks, not Debian's
            # unrelated generic live-image package list; no autoremove/force.
            self.assertEqual(packages,{'backend':'apt','operations':[{'remove':[
                'live-boot','live-boot-initramfs-tools','calamares','calamares-settings-debian']}]})
            cleanup=json.loads((root/'etc/calamares/modules/shellprocess.conf').read_text())
            self.assertFalse(cleanup['dontChroot']);self.assertIn('live-mode',cleanup['script'][1])
            for unit in ('e2scrub_all.timer','e2scrub_all.service','e2scrub_reap.service'):
                guard=root/('etc/systemd/system/'+unit+'.d/20-jr-live-storage.conf')
                self.assertEqual(guard.read_text(),'[Unit]\nConditionPathExists=!/usr/share/jr-installer/live-mode\n')
                self.assertFalse((root/('etc/systemd/system/'+unit)).exists())
    def test_missing_native_bus_helper_rejected_before_configuration_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.tree(root)
            (root/'usr/bin/dbus-launch').unlink()
            with self.assertRaisesRegex(ValueError,'native D-Bus X11 helper'):
                profile.configure(root)
            self.assertFalse((root/'etc/calamares/settings.conf').exists())
    def test_missing_ext4_tool_rejected_before_configuration_write(self):
        for name in ('mke2fs','e2fsck','resize2fs','mkfs.fat','fsck.fat'):
            with self.subTest(tool=name),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);self.tree(root)
                (root/'usr/sbin'/name).unlink()
                with self.assertRaisesRegex(ValueError,'Missing native filesystem tool'):
                    profile.configure(root)
                self.assertFalse((root/'etc/calamares/settings.conf').exists())
    def test_weaker_native_policy_rejected_before_configuration_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.tree(root,'yes')
            with self.assertRaises(ValueError):profile.configure(root)
            self.assertFalse((root/'etc/calamares/settings.conf').exists())
if __name__=='__main__':unittest.main()
