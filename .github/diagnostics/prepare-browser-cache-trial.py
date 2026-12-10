"""Test a normal on-disk APT metadata cache in the disposable browser VM."""
import ast,difflib,hashlib,json,subprocess,sys
from pathlib import Path
source,destination,reports=map(Path,sys.argv[1:])
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-browser-catalog-trial.py')),str(source),str(destination),str(reports)],check=True)
record=json.loads((reports/'fixture-provenance.json').read_text(encoding='utf-8'))
p=destination/'test-qemu.sh';original=p.read_bytes();text=original.decode('utf-8')
needle='tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"\n'
if text.count(needle)!=1:raise ValueError('Original extraction changed')
# The exact pinned container policy is checked before a late cache-only override.
# Signed indexes, repository policy, hooks and all authentication stay unchanged.
addition=('test "$(sha256sum "$root/etc/apt/apt.conf.d/docker-clean" | cut -d \' \' -f1)" = "484f60f8d215bf22008b5fe7dd8484350d7abd44655ea79accee79ce11976c81"\n'
          'printf \'Dir::Cache::pkgcache "/var/cache/apt/pkgcache.bin";\\n\' > "$root/etc/apt/apt.conf.d/zz-jr-metadata-cache-trial"\n'
          'chmod 0644 "$root/etc/apt/apt.conf.d/zz-jr-metadata-cache-trial"\n'
          'sha256sum "$root/etc/apt/apt.conf.d/zz-jr-metadata-cache-trial" > /evidence/apt-cache-overlay-SHA256SUMS\n'
          'chroot "$root" apt-config shell CACHE Dir::Cache::pkgcache | grep -Fx "CACHE=\'/var/cache/apt/pkgcache.bin\'"\n')
audit="""python3 - "$root" <<'JRCACHEAUDIT'
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]);records=[]
for name in ('etc/apt/apt.conf.d/docker-clean','etc/dpkg/dpkg.cfg.d/docker-apt-speedup','usr/sbin/policy-rc.d'):
    p=root/name;data=p.read_bytes()
    if len(data)>8192:raise ValueError('Unexpected container policy size')
    lines=[line.strip() for line in data.decode('utf-8').splitlines() if line.strip() and not line.lstrip().startswith('#')]
    records.append({'file':name,'sha256':hashlib.sha256(data).hexdigest(),'active_lines':lines})
Path('/evidence/apt-container-policy-audit.json').write_text(json.dumps({'notice':'Read-only contents of frozen container-origin configuration. No policy is executed or changed by this audit.','records':records},indent=2)+'\\n')
JRCACHEAUDIT
"""
updated=text.replace(needle,needle+audit+addition);p.write_text(updated,encoding='utf-8',newline='\n')
(reports/'apt-cache-fixture.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='canonical-browser-fixture',tofile='metadata-cache-browser-fixture')),encoding='utf-8',newline='\n')
record['fixtures']['test-qemu.sh']['before_cache_sha256']=hashlib.sha256(original).hexdigest()
record['fixtures']['test-qemu.sh']['trial_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
p=destination/'qemu-app-center.py';original=p.read_bytes();text=original.decode('utf-8')
needle="print('JR_APP_CENTER_NATIVE_LOG',native_log_tail(Path('/tmp/jr-app-center-test.log')),flush=True)"
if text.count(needle)!=1:raise ValueError('Original native log capture changed')
probe="""print('JR_APT_CACHE_EFFECTIVE_PATH',subprocess.check_output(['apt-config','shell','CACHE','Dir::Cache::pkgcache'],text=True).strip(),flush=True)
    cache=Path('/var/cache/apt/pkgcache.bin')
    if cache.exists():
        import stat
        info=cache.lstat()
        assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and not info.st_mode & 0o022,'Unsafe metadata cache permissions'
        print('JR_APT_METADATA_CACHE_STAT',json.dumps({'bytes':info.st_size,'uid':info.st_uid,'mode':oct(stat.S_IMODE(info.st_mode))}),flush=True)
    else:print('JR_APT_METADATA_CACHE_NOT_CREATED',flush=True)
    """
updated=text.replace(needle,probe+needle);ast.parse(updated);p.write_text(updated,encoding='utf-8',newline='\n')
(reports/'apt-cache-controller.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='canonical-browser-controller',tofile='metadata-cache-browser-controller')),encoding='utf-8',newline='\n')
record['fixtures']['qemu-app-center.py']['before_cache_sha256']=hashlib.sha256(original).hexdigest()
record['fixtures']['qemu-app-center.py']['trial_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
record['scope']+=' Trial enables only Dir::Cache::pkgcache at a root-owned standard metadata path. No prewarming, explicit cache-generation commands, new repositories, signature/authentication changes or deadline relaxation. Read-only post-operation cache stat is required safe if created. Production APT configuration unchanged; this is an unqualified performance hypothesis.'
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
