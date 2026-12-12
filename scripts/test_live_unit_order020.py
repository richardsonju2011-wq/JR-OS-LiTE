"""Use the actual Linux systemd dependency verifier, never start services."""
import os,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

@unittest.skipUnless(sys.platform=='linux' and shutil.which('systemd-analyze'),'Linux systemd verifier required')
class UnitOrderTests(unittest.TestCase):
    def check(self,unit,explicit_cycle=False):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'graphical.target').write_text('[Unit]\nDescription=Isolated qualification target\nWants=jr-live-self-test.service\n'+('After=jr-live-self-test.service\n' if explicit_cycle else ''))
            (root/'gdm.service').write_text('[Service]\nType=simple\nExecStart=/usr/bin/true\n')
            # Verify the real shipped unit's dependency graph without needing
            # the installed script in this non-booted CI environment.
            self.assertEqual(unit.count('ExecStart=/usr/bin/jr-live-self-test'),1)
            (root/'jr-live-self-test.service').write_text(unit.replace('ExecStart=/usr/bin/jr-live-self-test','ExecStart=/usr/bin/true'))
            env={**os.environ,'SYSTEMD_UNIT_PATH':str(root)+':/usr/lib/systemd/system:/lib/systemd/system'}
            return subprocess.run(['systemd-analyze','verify','--man=no',str(root/'graphical.target')],
                                  env=env,text=True,capture_output=True,timeout=20)
    def test_actual_unit_orders_without_a_target_cycle(self):
        unit=(ROOT/'release/jr-live-self-test.service').read_text()
        result=self.check(unit)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertNotIn('ordering cycle',result.stderr.lower())
        # Native systemd accepted the old graph too: it is not proof of an
        # ordering cycle. Preserve that falsification rather than relabeling
        # the runtime failure as a confirmed static dependency defect.
        previous=unit.replace('After=gdm.service','After=graphical.target').replace('Type=simple','Type=oneshot')
        result=self.check(previous)
        self.assertEqual(result.returncode,0,result.stderr)
        # An explicit contradictory edge must still be rejected by the real
        # verifier. This negative control is not an actual OS boot test.
        result=self.check(previous,explicit_cycle=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('ordering cycle',result.stderr.lower())
if __name__=='__main__':unittest.main()
