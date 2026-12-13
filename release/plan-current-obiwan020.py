"""Plan new-rootfs qualification while preserving frozen security input guards.
No old rootfs pass is transferred to changed product bytes. Actual same-build
Lite/GNOME/security/fsck qualification is mandatory before composition.
"""
import argparse,hashlib,importlib.util,json,re,subprocess,tarfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('qualified_inputs',Path(__file__).with_name('check-qualified-compose-inputs.py'))
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
KERNEL_TREE='87a1bd1b215713b9c17499ca21a91cc525c3d8b4'

def verify_payload(archive,source):
    build=(source/'debian/build-rootfs.sh').read_text()
    match=re.search(r'^for component in ([a-z_ ]+); do$',build,re.M)
    if match is None:raise ValueError('Unknown runtime deployment list')
    names=match.group(1).split()
    expected={'usr/share/jr-os-lite/'+name+'.py':core.digest(source/'scripts'/(name+'.py')) for name in names}
    found={}
    with tarfile.open(archive,'r|gz') as tar:
        for item in tar:
            name=item.name.removeprefix('./')
            if name not in expected:continue
            if not item.isfile() or item.size>32*1024*1024 or name in found:
                raise ValueError('Linked, oversized or duplicate runtime payload: '+name)
            digest=hashlib.sha256()
            with tar.extractfile(item) as stream:
                while chunk:=stream.read(1024*1024):digest.update(chunk)
            actual=digest.hexdigest()
            if actual!=expected[name]:raise ValueError('Current source/runtime mismatch: '+name)
            found[name]=actual
    if set(found)!=set(expected):raise ValueError('Missing current runtime payload')
    return found

def plan(expected,paths,kernel,certificate,archive,source):
    security={k:v for k,v in expected.items() if k not in ('kernel','rootfs')}
    if set(security)!= {'config','reference','systemd_shared','systemd_core'}:
        raise ValueError('Security input guard set differs')
    verified=core.verify(security,paths)
    payload=verify_payload(archive,source)
    return {'matched_non_kernel_security_inputs':verified['matched_qualified_inputs'],
        'previous_rootfs_sha256':expected['rootfs'],'current_rootfs_sha256':core.digest(archive),
        'current_source_runtime_members':payload,'previous_kernel_sha256':expected['kernel'],
        'current_kernel_sha256':core.digest(kernel),
        'current_public_module_certificate_sha256':core.digest(certificate),
        'same_build_runtime_qualification_required':True,'new_rootfs_qualified':False,
        'kernel_qualified':False,'physical_boot_qualified':False,
        'notice':'New rootfs is not covered by historical runtime passes; current same-build Lite/GNOME/security/fsck must pass. No private key is exported.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('manifest',type=Path)
    parser.add_argument('--kernel-dir',type=Path,required=True);parser.add_argument('--rootfs-dir',type=Path,required=True)
    parser.add_argument('--source',type=Path,required=True);args=parser.parse_args()
    tree=subprocess.check_output(['git','-C',str(args.source),'rev-parse','HEAD:kernel'],text=True).strip()
    if tree!=KERNEL_TREE:raise ValueError('Frozen kernel source/config/tooling tree differs')
    root=args.kernel_dir
    paths={'config':root/'jr.config','reference':root/'reference.config',
        'systemd_shared':root/'systemd-overlay/usr/lib/aarch64-linux-gnu/systemd/libsystemd-shared-257.so',
        'systemd_core':root/'systemd-overlay/usr/lib/aarch64-linux-gnu/systemd/libsystemd-core-257.so'}
    result=plan(json.loads(args.manifest.read_text())['sha256'],paths,
        root/'kernel-build/arch/arm64/boot/Image',root/'kernel-build/certs/signing_key.x509',
        args.rootfs_dir/'jr-os-lite-arm64.tar.gz',args.source)
    result['source_commit']=subprocess.check_output(['git','-C',str(args.source),'rev-parse','HEAD'],text=True).strip()
    result['unchanged_kernel_source_tree']=tree
    print(json.dumps(result,indent=2))
