"""Read-only audit of the frozen live image; stage complete Debian sources.

No bootability inference, device writes, account changes or public publication.
"""
import argparse,configparser,hashlib,json,os,re,shutil,subprocess,tarfile,tempfile
from pathlib import Path
SHA='9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996'
AUDIT_SHA='5f1a0eaf7818eb2ae45781125c494158f387f2bb90f02e59a9dbaf086730e592'
SAFETY_SHA='c81c012b56aa01a1b4bd5ead75bd0087a128cfa4e3e16474fbe31e22c65157f4'

def digest(path):
    if path.is_symlink() or not path.is_file():raise ValueError('Regular file required')
    value=hashlib.sha256()
    with path.open('rb') as stream:
        while block:=stream.read(1024*1024):value.update(block)
    return value.hexdigest()

def safety(root):
    shadow=dict(line.split(':',2)[:2] for line in (root/'etc/shadow').read_text().splitlines())
    if not shadow.get('root','').startswith(('!','*')):raise ValueError('Root account is not locked')
    for line in (root/'etc/passwd').read_text().splitlines():
        fields=line.split(':')
        if 1000<=int(fields[2])<65534:raise ValueError('Unexpected pre-created human account')
    if list((root/'etc').glob('jr-test-*')) or (root/'root/jr-ci-password').exists():raise ValueError('Private QA data present')
    cfg=configparser.ConfigParser();cfg.read(root/'etc/gdm3/daemon.conf')
    if cfg.getboolean('daemon','AutomaticLoginEnable',fallback=False):raise ValueError('Unexpected autologin')
    media=configparser.ConfigParser();media.read(root/'usr/share/glib-2.0/schemas/99-jr-live.gschema.override')
    for key in ('automount','automount-open'):
        if media.getboolean('org.gnome.desktop.media-handling',key):raise ValueError('Desktop automount enabled')
    marker=root/'usr/share/jr-installer/live-mode'
    if not marker.is_file():raise ValueError('Missing live storage policy marker')
    for unit in ('e2scrub_all.timer','e2scrub_all.service','e2scrub_reap.service'):
        text=(root/'etc/systemd/system'/f'{unit}.d/20-jr-live-storage.conf').read_text()
        if 'ConditionPathExists=!/usr/share/jr-installer/live-mode' not in text:raise ValueError('Missing live storage guard')
    if list((root/'etc/systemd/system/multi-user.target.wants').glob('*android*')):raise ValueError('Android enabled at boot')
    return {'root_locked':True,'no_precreated_human_account':True,'autologin':False,
            'desktop_automount':False,'live_maintenance_guarded':True,'android_enabled_at_startup':False}

def root_file(root,relative):
    """Resolve image symlinks inside the image, including absolute links."""
    parts=list(Path(relative).parts)
    for unused in range(32):
        current=root
        for index,part in enumerate(parts):
            if part in ('','.', '..'):raise ValueError('Unsafe image path')
            current=current/part
            if current.is_symlink():
                target=os.readlink(current)
                parent=[] if target.startswith('/') else parts[:index]
                for item in Path(target).parts:
                    if item in ('/','.',''):continue
                    if item=='..':
                        if not parent:raise ValueError('Image symlink escapes root')
                        parent.pop()
                    else:parent.append(item)
                parts=parent+parts[index+1:];break
        else:return current
    raise ValueError('Image symlink loop')

def collect(root,inventory,out,expected=None):
    if out.exists():raise FileExistsError('New staging directory required')
    out.mkdir();copyrights=out/'copyrights';copyrights.mkdir()
    sources=set();packages=[]
    for line in inventory.read_text().splitlines():
        binary,version,source,source_version=line.split('\t')
        name=binary.split(':')[0];source=source or name;source_version=source_version or version
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*',source) or not re.fullmatch(r'[A-Za-z0-9.+:~_-]+',source_version):raise ValueError('Invalid source identity')
        license=root_file(root,'usr/share/doc/'+name+'/copyright')
        if not license.is_file():raise ValueError('Missing package copyright: '+name)
        destination=copyrights/(name+'.txt');shutil.copyfile(license,destination)
        sources.add((source,source_version));packages.append({'binary':binary,'version':version,'source':source,'source_version':source_version,'copyright_sha256':digest(destination)})
    # Signed kernel wrappers and statically linked packages can embed sources
    # which are not the source package named by the installed binary itself.
    status=(root/'var/lib/dpkg/status').read_text()
    for paragraph in status.split('\n\n'):
        unfolded=re.sub(r'\n[ \t]+',' ',paragraph)
        for field in ('Built-Using','Static-Built-Using'):
            for value in re.findall(r'^'+field+r': (.+)$',unfolded,re.M):
                for member in value.split(','):
                    match=re.fullmatch(r'\s*([a-z0-9][a-z0-9+.-]*)\s*\(=\s*([A-Za-z0-9.+:~_-]+)\)\s*',member)
                    if not match:raise ValueError('Unrecognized embedded source identity')
                    sources.add(match.groups())
    if expected is not None:
        if packages!=expected['packages']:raise ValueError('Reconstructed package/copyright identity changed')
        if sources!={(r['source'],r['version']) for r in expected['source_files']}:raise ValueError('Reconstructed source coverage changed')
    records=[];bundle=None;size=0;number=0
    try:
        for index,(source,version) in enumerate(sorted(sources)):
            if shutil.disk_usage(out).free<1024**3:raise RuntimeError('Insufficient temporary storage for source audit')
            with tempfile.TemporaryDirectory(prefix='jr-source-') as d:
                subprocess.run(['apt-get','--download-only','--only-source','source',source+'='+version],cwd=d,check=True)
                files=sorted(Path(d).iterdir())
                if not any(p.suffix=='.dsc' for p in files):raise ValueError('No corresponding source descriptor')
                if expected is not None:
                    wanted={r['file']:r['sha256'] for r in expected['source_files'] if (r['source'],r['version'])==(source,version)}
                    actual={p.name:digest(p) for p in files}
                    if actual!=wanted:raise ValueError('Reconstructed corresponding-source bytes changed: '+source)
                total=sum(p.stat().st_size for p in files if p.is_file())
                if total>1500*1024**2:raise ValueError('Source package exceeds release asset budget')
                if bundle is None or size+total>1500*1024**2:
                    if bundle:bundle.close()
                    number+=1;size=0;bundle=tarfile.open(out/f'Debian-corresponding-sources-{number:02}.tar','w')
                for p in files:
                    if p.is_symlink() or not p.is_file():raise ValueError('Unexpected source download member')
                    records.append({'source':source,'version':version,'file':p.name,'sha256':digest(p),'bundle':number})
                    bundle.add(p,arcname=f'{index:04}/{p.name}',recursive=False)
                size+=total
    finally:
        if bundle:bundle.close()
    with tarfile.open(out/'Debian-copyrights.tar.gz','w:gz') as archive:
        archive.add(copyrights,arcname='copyrights')
        archive.add(root/'usr/share/common-licenses',arcname='common-licenses')
    result={'all_package_copyrights_retained':True,'all_corresponding_sources_downloaded':True,'packages':packages,'source_files':records}
    if expected is not None:result['qualification_reused_from_audit_sha256']=AUDIT_SHA
    (out/'source-license-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    if not Path('/.dockerenv').is_file():raise PermissionError('Disposable Linux container required')
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('iso',type=Path);p.add_argument('inventory',type=Path);p.add_argument('out',type=Path);p.add_argument('--reuse-audit',type=Path)
    a=p.parse_args()
    if digest(a.iso)!=SHA:raise ValueError('Image differs from qualified frozen preview input')
    if a.reuse_audit:
        if digest(a.reuse_audit/'source-license-audit.json')!=AUDIT_SHA or digest(a.reuse_audit/'preview-safety.json')!=SAFETY_SHA:raise ValueError('Original qualification evidence differs')
        expected=json.loads((a.reuse_audit/'source-license-audit.json').read_text())
        original=json.loads((a.reuse_audit/'preview-safety.json').read_text())
        if original['source_iso_sha256']!=SHA or not expected['all_package_copyrights_retained'] or not expected['all_corresponding_sources_downloaded']:raise ValueError('Invalid original qualification')
        state=original['audit']
    else:state=safety(a.root);expected=None
    collect(a.root,a.inventory,a.out,expected)
    (a.out/'preview-safety.json').write_text(json.dumps({'source_iso_sha256':SHA,'audit':state,'physical_hardware_verified':False,'secure_boot_qualified':False,'rc1_complete':False},indent=2)+'\n')
