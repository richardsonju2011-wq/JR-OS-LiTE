"""Changed inputs cannot inherit passes; a fresh kernel is never a plan pass."""
import hashlib,importlib.util,tempfile,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('plan',Path(__file__).resolve().parents[1]/'release/plan-kernel-requalification020.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class PlanTests(unittest.TestCase):
    def test_identical_userland_still_requires_real_new_kernel_tests(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);paths={}
            for name in ('config','reference','systemd_shared','systemd_core','rootfs'):
                paths[name]=root/name;paths[name].write_bytes(name.encode())
            kernel=root/'kernel';kernel.write_bytes(b'new kernel fixture')
            cert=root/'public-cert';cert.write_bytes(b'public certificate fixture')
            expected={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}
            expected['kernel']='0'*64
            result=module.plan(expected,paths,kernel,cert)
            self.assertFalse(result['kernel_qualified']);self.assertTrue(result['same_build_runtime_qualification_required'])
            paths['rootfs'].write_bytes(b'changed payload')
            with self.assertRaises(ValueError):module.plan(expected,paths,kernel,cert)
if __name__=='__main__':unittest.main()
