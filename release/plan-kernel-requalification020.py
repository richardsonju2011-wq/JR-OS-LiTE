"""Require identical userland/config while scheduling real fresh-kernel tests.

This never qualifies a kernel. Kbuild generates a new private module-signing
key per disposable build; do not export/reuse that key to force byte identity.
"""
import argparse,importlib.util,json
from pathlib import Path
spec=importlib.util.spec_from_file_location('qualified_inputs',Path(__file__).with_name('check-qualified-compose-inputs.py'))
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def plan(expected,paths,kernel,certificate):
    selected={k:v for k,v in expected.items() if k!='kernel'}
    result=core.verify(selected,paths)
    return {'matched_non_kernel_inputs':result['matched_qualified_inputs'],
        'previous_kernel_sha256':expected['kernel'],'current_kernel_sha256':core.digest(kernel),
        'current_public_module_certificate_sha256':core.digest(certificate),
        'same_build_runtime_qualification_required':True,'kernel_qualified':False,
        'notice':'No private key is read or uploaded. Real signature/security/desktop/fsck tests must pass before composition.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('manifest',type=Path)
    parser.add_argument('--kernel-dir',type=Path,required=True);parser.add_argument('--rootfs-dir',type=Path,required=True);args=parser.parse_args()
    root=args.kernel_dir
    paths={'config':root/'jr.config','reference':root/'reference.config',
           'systemd_shared':root/'systemd-overlay/usr/lib/aarch64-linux-gnu/systemd/libsystemd-shared-257.so',
           'systemd_core':root/'systemd-overlay/usr/lib/aarch64-linux-gnu/systemd/libsystemd-core-257.so',
           'rootfs':args.rootfs_dir/'jr-os-lite-arm64.tar.gz'}
    print(json.dumps(plan(json.loads(args.manifest.read_text())['sha256'],paths,
        root/'kernel-build/arch/arm64/boot/Image',root/'kernel-build/certs/signing_key.x509'),indent=2))
