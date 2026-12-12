"""Fail closed before reusing earlier virtual qualification for composition."""
import argparse,hashlib,json,stat
from pathlib import Path

def digest(path):
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):raise ValueError('Regular input required: '+str(path))
    value=hashlib.sha256()
    with path.open('rb') as stream:
        while block:=stream.read(1024*1024):value.update(block)
    return value.hexdigest()

def verify(expected,paths):
    if set(expected)!=set(paths):raise ValueError('Qualified input set differs')
    results={name:digest(path) for name,path in paths.items()}
    if results!=expected:raise ValueError('Qualified input identity changed: '+','.join(k for k in results if results[k]!=expected[k]))
    return {'matched_qualified_inputs':results,'repeated_runtime_tests':False,
            'scope':'Input identity permits reuse only of the recorded virtual tests; not a boot or physical test.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('manifest',type=Path)
    parser.add_argument('--kernel-dir',type=Path,default=Path('/out'))
    parser.add_argument('--rootfs-dir',type=Path,default=Path('/current-rootfs'));args=parser.parse_args()
    expected=json.loads(args.manifest.read_text())['sha256']
    paths={'kernel':args.kernel_dir/'kernel-build/arch/arm64/boot/Image','config':args.kernel_dir/'jr.config',
           'reference':args.kernel_dir/'reference.config',
           'systemd_shared':args.kernel_dir/'systemd-overlay/usr/lib/aarch64-linux-gnu/systemd/libsystemd-shared-257.so',
           'systemd_core':args.kernel_dir/'systemd-overlay/usr/lib/aarch64-linux-gnu/systemd/libsystemd-core-257.so',
           'rootfs':args.rootfs_dir/'jr-os-lite-arm64.tar.gz'}
    print(json.dumps(verify(expected,paths),indent=2))
