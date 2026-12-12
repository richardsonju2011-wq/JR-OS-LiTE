"""Require the native current-boot/current-process setup readiness event."""
import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('handoff',Path(__file__).resolve().parents[1]/'release/live-splash-handoff.py')
handoff=importlib.util.module_from_spec(spec);spec.loader.exec_module(handoff)

class SplashTests(unittest.TestCase):
    def test_current_native_event_only(self):
        record={'MESSAGE_ID':handoff.STARTUP,'_UID':'102','_PID':'650','_BOOT_ID':'current'}
        self.assertTrue(handoff.matching_ready([record],102,650,'current'))
        for key,value in [('MESSAGE_ID','other'),('_UID','1000'),('_PID','649'),('_BOOT_ID','previous')]:
            with self.subTest(key=key):self.assertFalse(handoff.matching_ready([{**record,key:value}],102,650,'current'))
        self.assertFalse(handoff.matching_ready([],102,650,'current'))
        self.assertFalse(handoff.matching_ready([{}],102,650,'current'))
if __name__=='__main__':unittest.main()
