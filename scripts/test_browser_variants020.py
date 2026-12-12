"""Compile actual generated browser fixtures; never run simulated browser boots."""
import ast,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BrowserVariantsTests(unittest.TestCase):
    def test_native_variants_preserve_sandbox_and_security_assertions(self):
        for browser,package in [('firefox','firefox-esr'),('chromium','chromium')]:
            with self.subTest(browser=browser),tempfile.TemporaryDirectory() as temp:
                fixture=Path(temp)/'fixture';fixture.mkdir()
                for name in ['qemu-app-center.py','qemu-setup-ui.py','test-qemu.sh']:
                    shutil.copyfile(ROOT/'debian'/name,fixture/name)
                subprocess.run([sys.executable,'-B',str(ROOT/'.github/diagnostics/prepare-browser-trial.py'),str(ROOT/'debian'),str(fixture),str(Path(temp)/'reports'),'installed',browser],cwd=ROOT,check=True)
                controller=(fixture/'qemu-app-center.py').read_text()
                setup=(fixture/'qemu-setup-ui.py').read_text()
                ast.parse(controller);ast.parse(setup)
                self.assertIn("PACKAGE='"+package+"'",controller)
                self.assertIn("'--browser','"+browser+"'",controller)
                self.assertIn("choices=('later','"+browser+"')",setup)
                self.assertNotIn('--no-sandbox',controller)
                self.assertNotIn('--disable-setuid-sandbox',controller)
                self.assertIn('Incorrect password removed the native lock',controller)
                self.assertIn('protected core package versions',controller)
                self.assertIn('ordinary '+('Firefox' if browser=='firefox' else 'Chromium')+' window close',controller)
                if browser=='chromium':self.assertNotIn('--no-remote',controller)
    def test_reboot_profile_retains_real_boot_and_native_gdm_password_assertions(self):
        for browser in ['firefox','chromium']:
            with self.subTest(browser=browser),tempfile.TemporaryDirectory() as temp:
                fixture=Path(temp)/'fixture';fixture.mkdir()
                for name in ['qemu-app-center.py','qemu-setup-ui.py','test-qemu.sh','qemu-desktop-check']:
                    shutil.copyfile(ROOT/'debian'/name,fixture/name)
                subprocess.run([sys.executable,'-B',str(ROOT/'.github/diagnostics/prepare-browser-reboot.py'),str(ROOT/'debian'),str(fixture),str(Path(temp)/'reports'),browser],cwd=ROOT,check=True)
                resume=(fixture/'qemu-browser-resume.py').read_text();controller=(fixture/'qemu-app-center.py').read_text()
                ast.parse(resume);ast.parse(controller)
                self.assertIn('No real guest reboot occurred',resume)
                self.assertIn('JR_SETUP_REBOOT_WRONG_PASSWORD_DENIED',resume)
                self.assertIn('Persisted user state changed',resume)
                self.assertIn("state['package_version']",resume)
                self.assertIn('actual installed browser window after reboot',resume)
                self.assertNotIn('--no-sandbox',resume)
                self.assertIn('JR_BROWSER_AUTHENTICATED_REBOOT_PERSISTENCE_PASSED',(fixture/'test-qemu.sh').read_text())
                self.assertIn('raise SystemExit(0)',controller)
if __name__=='__main__':unittest.main()
