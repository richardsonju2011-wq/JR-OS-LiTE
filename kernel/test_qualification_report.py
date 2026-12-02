"""Reject incomplete/false qualification evidence; fixtures are not VM results."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('qualification_report',Path(__file__).with_name('qualification-report.py'))
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

class QualificationReportTests(unittest.TestCase):
    def fixture(self,folder):
        repo=Path(__file__).resolve().parents[1]
        evidence=repo/'hardware/build013-evidence'
        for name in ('runtime-security.json','dt-validation.json','reference.config','jr.config','kernel-version.txt'):
            (folder/name).write_bytes((evidence/name).read_bytes())
        guest={'boot_id':'first','second_boot_id':'second','same_kernel_release':'6.6.141-jr013+',
          'samples':[{'desktop_rss_kib':12000,'mem_available_kib':800000,'mem_total_kib':1000000} for _ in range(61)],
          'desktop_restarts':[{} for _ in range(5)],'stability_seconds':600,
          'lockdown':'none [integrity] confidentiality','android_prerequisites':{'runtime_started':False},
          'failed_units':'','installer':{**dict.fromkeys(('native_gui','review_gate','invalid_extension_rejected','existing_destination_rejected','actual_candidate_copied','gui_cancellation_and_retry','speed_and_eta_displayed'),True),'deployed_large_image_copy_qualified':True}}
        (folder/'extended-guest.json').write_text(json.dumps(guest))
        (folder/'extended-host.json').write_text(json.dumps(dict.fromkeys(('clean_shutdown_and_fsck','copied_candidate_booted','postcopy_sha256_matched','installed_native_desktop_reboot'),True)))
        return guest
    def test_valid_virtual_evidence_never_authorizes_physical_release(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory); self.fixture(folder)
            report=module.qualify(folder)
            self.assertFalse(report['physical_binary_release_authorized'])
            self.assertFalse(report['stable'])
    def test_missing_reboot_short_window_and_missing_installer_fail(self):
        for change in ({'second_boot_id':'first'},{'stability_seconds':599},{'samples':[]}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                folder=Path(directory); guest=self.fixture(folder);guest.update(change)
                (folder/'extended-guest.json').write_text(json.dumps(guest))
                with self.assertRaises(AssertionError): module.qualify(folder)
    def test_security_rejection_failure_blocks_report(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory); self.fixture(folder)
            path=folder/'runtime-security.json'; data=json.loads(path.read_text()); data['unsigned_module_rejected']=False
            path.write_text(json.dumps(data))
            with self.assertRaises(AssertionError): module.qualify(folder)
    def test_missing_host_boot_proof_blocks_report(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory); self.fixture(folder)
            (folder/'extended-host.json').unlink()
            with self.assertRaises(FileNotFoundError): module.qualify(folder)

if __name__=='__main__': unittest.main(verbosity=2)
