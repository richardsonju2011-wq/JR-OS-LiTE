"""Boot the qualified notification-binding trial without editing the product."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys

source,destination,reports=map(Path,sys.argv[1:4]);profile=sys.argv[4]
if profile not in ('baseline','ctypes'):raise ValueError('Unknown binding profile')
reports.mkdir(parents=True,exist_ok=False)
product=source.parent/'scripts/shell.py';trial=destination/'shell-binding-trial.py'
trial.write_bytes(product.read_bytes())
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-shell-context.py')),
                str(product),str(trial),str(reports),profile],check=True)
p=destination/'test-qemu.sh';original=(source/'test-qemu.sh').read_bytes()
if p.read_bytes()!=original:raise ValueError('Expected an unchanged separate fixture')
text=original.decode('utf-8').replace('\r\n','\n')
needle='tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"\n'
if text.count(needle)!=1:raise ValueError('Original extraction changed')
sha=hashlib.sha256(product.read_bytes()).hexdigest()
overlay=('test "$(sha256sum "$root/usr/share/jr-os-lite/shell.py" | cut -d \' \' -f1)" = "'+sha+'"\n'
         'sha256sum "$root/usr/share/jr-os-lite/shell.py" /input/debian/shell-binding-trial.py > /evidence/shell-overlay-SHA256SUMS\n'
         'install -m 0644 /input/debian/shell-binding-trial.py "$root/usr/share/jr-os-lite/shell.py"\n')
updated=text.replace(needle,needle+overlay);p.write_text(updated,encoding='utf-8',newline='\n')
(reports/'test-qemu.sh.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='original-fixture',tofile='binding-boot-fixture')),encoding='utf-8',newline='\n')
record=json.loads((reports/'fixture-provenance.json').read_text(encoding='utf-8'))
record['scope']='Disposable actual Lite OS boot with unchanged real delayed negative/positive PAM, same native agent PID, full desktop memory accounting, shutdown/fsck. Only the shell notification main-context binding differs; neither Android nor authentication policy is edited. Base archive frozen. No production adoption or below-100-MiB claim.'
record['test_fixture']={'original_sha256':hashlib.sha256(original).hexdigest(),'trial_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')

# Keep actual native PAM controls intact; additionally require the selected
# binding to own the real notification service and survive its D-Bus call.
p=destination/'qemu-auth-agent.py';original=(source/'qemu-auth-agent.py').read_bytes()
if p.read_bytes()!=original:raise ValueError('Expected exact native authorization fixture')
text=original.decode('utf-8').replace('\r\n','\n')
needle="print('JR_AUTH_AGENT_EXPERIMENT_COMPLETED native PAM controls passed; memory target not asserted',flush=True)"
if text.count(needle)!=1:raise ValueError('Native completion assertion changed')
probe="""shells=[]
for directory in Path('/proc').glob('[0-9]*'):
    try:
        status=dict(line.split(':',1) for line in (directory/'status').read_text().splitlines())
        if int(status['Uid'].split()[0])!=int(uid):continue
        command=(directory/'cmdline').read_bytes().split(b'\\0')
        if b'/usr/share/jr-os-lite/desktop.py' in command and b'--shell' in command:shells.append(directory)
    except (FileNotFoundError,ProcessLookupError):continue
assert len(shells)==1,'Expected one actual JR shell process'
shell=shells[0]
libraries=sorted({line.split()[-1] for line in (shell/'maps').read_text().splitlines() if len(line.split())>=6 and '.so' in line.split()[-1]})
assert any('/gi/' in name for name in libraries)==EXPECTED_GI,'Unexpected actual notification binding'
call('python3','-B','-c',"import dbus;b=dbus.SessionBus();o=b.get_object('org.freedesktop.Notifications','/org/freedesktop/Notifications');i=dbus.Interface(o,'org.freedesktop.Notifications');n=i.Notify('JR qualification',0,'','Native notification binding','Actual session D-Bus delivery',dbus.Array([],signature='s'),dbus.Dictionary({},signature='sv'),3000);assert int(n)>0;print('delivered')")
assert shell.exists(),'Shell exited after actual notification delivery'
print('JR_SHELL_NATIVE_BINDING_NOTIFICATION_PASSED',json.dumps({'pid':int(shell.name),'profile':BINDING_PROFILE,'libraries':libraries}),flush=True)
""".replace('EXPECTED_GI',str(profile=='baseline')).replace('BINDING_PROFILE',repr(profile))
updated=text.replace(needle,probe+needle);ast.parse(updated)
p.write_text(updated,encoding='utf-8',newline='\n')
(reports/'qemu-auth-agent.py.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='qualified-native-auth',tofile='binding-native-auth')),encoding='utf-8',newline='\n')
record['native_auth_fixture']={'original_sha256':hashlib.sha256(original).hexdigest(),'trial_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
