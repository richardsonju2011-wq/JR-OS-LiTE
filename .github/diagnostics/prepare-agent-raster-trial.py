"""Compare only native agent icon assets, atop the qualified lean binding."""
import ast,difflib,hashlib,json,shutil,subprocess,sys
from pathlib import Path
source,destination,reports=map(Path,sys.argv[1:4]);profile=sys.argv[4]
if profile not in ('baseline','raster'):raise ValueError('Unknown icon profile')
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-shell-boot-trial.py')),str(source),str(destination),str(reports),'ctypes'],check=True)
record=json.loads((reports/'fixture-provenance.json').read_text(encoding='utf-8'))
if profile=='raster':
    shutil.copyfile(Path(__file__).with_name('build-agent-raster-icons.py'),destination/'build-agent-raster-icons.py')
    p=destination/'test-qemu.sh';original=p.read_bytes();text=original.decode('utf-8')
    needle='PYPROFILE\nfi\n'
    if text.count(needle)!=1:raise ValueError('Original per-agent profile fixture changed')
    addition=('JR_DISPOSABLE_ICON_TRIAL=1 python3 -B /input/debian/build-agent-raster-icons.py "$root"\n'
              'cp "$root/usr/share/icons/JR-Lite-Auth-Raster/derived-assets.json" /evidence/derived-assets.json\n')
    updated=text.replace(needle,needle+addition);p.write_text(updated,encoding='utf-8',newline='\n')
    record['test_fixture']['before_raster_sha256']=hashlib.sha256(original).hexdigest()
    record['test_fixture']['trial_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    record['raster_builder_sha256']=hashlib.sha256((destination/'build-agent-raster-icons.py').read_bytes()).hexdigest()
    (reports/'raster-fixture.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='lean-binding-fixture',tofile='native-raster-fixture')),encoding='utf-8',newline='\n')
p=destination/'qemu-auth-agent.py';original=p.read_bytes();text=original.decode('utf-8')
needle="print('JR_AUTH_AGENT_EXPERIMENT_COMPLETED native PAM controls passed; memory target not asserted',flush=True)"
if text.count(needle)!=1:raise ValueError('Original PAM completion changed')
probe="""environment=dict(item.split(b'=',1) for item in Path(f'/proc/{pid}/environ').read_bytes().split(b'\\0') if b'=' in item)
config=environment.get(b'XDG_CONFIG_DIRS',b'').decode()
assert config.startswith('/usr/share/jr-lite-agent-config:')==EXPECT_RASTER,'Agent-only theme environment mismatch'
print('JR_NATIVE_AGENT_ICON_PROFILE',PROFILE_VALUE,'same_agent_pid='+str(pid),flush=True)
""".replace('EXPECT_RASTER',str(profile=='raster')).replace('PROFILE_VALUE',repr(profile))
if profile=='raster':
    # A separate read-only GTK client uses the actual agent's config search path.
    # It exits after measurements and never touches the native authentication.
    code="import gi;gi.require_version('Gtk','3.0');from gi.repository import Gtk;s=Gtk.Settings.get_default();assert s.get_property('gtk-icon-theme-name')=='JR-Lite-Auth-Raster';t=Gtk.IconTheme.get_default();names=['avatar-default','dialog-error','system-users','dialog-password','gtk-dialog-authentication'];paths=[t.lookup_icon(n,48,0).get_filename() for n in names];assert all(p.startswith('/usr/share/icons/JR-Lite-Auth-Raster/') and p.endswith('.png') for p in paths);print(paths)"
    probe+="print('JR_NATIVE_AGENT_RASTER_LOOKUP',call('env','XDG_CONFIG_DIRS='+config,'python3','-B','-c',"+repr(code)+").stdout,flush=True)\n"
updated=text.replace(needle,probe+needle);ast.parse(updated);p.write_text(updated,encoding='utf-8',newline='\n')
record['icon_profile']=profile
record['native_auth_fixture']['before_icon_sha256']=hashlib.sha256(original).hexdigest()
record['native_auth_fixture']['trial_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(reports/'icon-auth-fixture.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='qualified-lean-auth',tofile='icon-profile-auth')),encoding='utf-8',newline='\n')
record['scope']='Both profiles use the qualified lean notification binding and same frozen archive. Baseline retains stock native icons; raster changes only the native lxpolkit XDG_CONFIG_DIRS and pre-rendered installed Yaru icons and the exact existing Evolution Data Server password PNG with copied copyright/hash provenance and stock fallback. No agent binary, PAM/Polkit/lock policy, kernel or Android change; same native delayed negative/positive authorization and fsck retained. No production adoption or memory result inferred.'
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
