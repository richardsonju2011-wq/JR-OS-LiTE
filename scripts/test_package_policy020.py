"""Fail-closed state checks and one-query regression; no package mutations."""
import hashlib,json,os,shutil,subprocess,unittest
from unittest.mock import Mock,patch
import package_policy as policy

VERSIONS={'systemd':'257.13-1~deb13u1','libsystemd-shared':'257.13-1~deb13u1'}
ROWS=''.join(name+'\t'+version+'\thold\tok\tinstalled\n' for name,version in VERSIONS.items())

class ProtectedPackageTests(unittest.TestCase):
    def test_all_protected_states_are_required(self):
        policy.verify_protected_rows(ROWS,VERSIONS)
        bad=[ROWS.replace('hold','install',1),ROWS.replace('ok','reinstreq',1),
             ROWS.replace('installed','unpacked',1),ROWS.replace('257.13','999',1),
             ROWS+ROWS.splitlines(True)[0],ROWS.splitlines(True)[0],
             ROWS.replace('systemd\t','unknown\t',1),ROWS.replace('\t',' ',1),'']
        for value in bad:
            with self.subTest(value=value),self.assertRaises(RuntimeError):
                policy.verify_protected_rows(value,VERSIONS)
    def test_one_query_keeps_versions_holds_and_override_integrity(self):
        content=b'qualified fixture binary';digest=hashlib.sha256(content).hexdigest()
        data={'protected_versions':VERSIONS,'userspace_overrides':{'/usr/libexec/at-spi2-registryd':digest}}
        record=Mock();record.read_text.return_value=json.dumps(data)
        with patch.object(policy,'POLICY',record),patch.object(policy.subprocess,'check_output',return_value=ROWS) as query,patch.object(policy,'Path') as path:
            path.return_value.read_bytes.return_value=content
            self.assertEqual(policy.verify_installed_policy(),data)
            self.assertEqual(query.call_count,1)
            args=query.call_args.args[0]
            self.assertEqual(args[:3],['dpkg-query','-W','-f='+policy.PACKAGE_STATE_FORMAT])
            self.assertEqual(args[3:],sorted(VERSIONS))
            self.assertEqual(query.call_args.kwargs['timeout'],30)
            path.return_value.read_bytes.return_value=b'tampered'
            with self.assertRaisesRegex(RuntimeError,'integrity'):policy.verify_installed_policy()
    def test_query_failure_and_timeout_fail_closed(self):
        record=Mock();record.read_text.return_value=json.dumps({'protected_versions':VERSIONS})
        for error in [subprocess.CalledProcessError(1,['dpkg-query']),subprocess.TimeoutExpired(['dpkg-query'],30)]:
            with self.subTest(error=type(error).__name__),patch.object(policy,'POLICY',record),patch.object(policy.subprocess,'check_output',side_effect=error),self.assertRaisesRegex(RuntimeError,'could not verify'):
                policy.verify_installed_policy()
    @unittest.skipUnless(os.name=='posix' and shutil.which('dpkg-query'),'Linux read-only dpkg format check')
    def test_real_dpkg_fields_without_changing_selections(self):
        output=subprocess.check_output(['dpkg-query','-W','-f='+policy.PACKAGE_STATE_FORMAT,'bash'],text=True,timeout=30)
        fields=output.rstrip('\n').split('\t');self.assertEqual(len(fields),5)
        self.assertEqual(fields[0],'bash');self.assertEqual(fields[3:],[ 'ok','installed'])
        if fields[2]!='hold':
            with self.assertRaises(RuntimeError):policy.verify_protected_rows(output,{'bash':fields[1]})

if __name__=='__main__':unittest.main()
