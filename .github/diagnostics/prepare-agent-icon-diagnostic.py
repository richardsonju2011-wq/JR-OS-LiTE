"""Read native GTK icon lookup diagnostics without changing authentication."""
import ast,difflib,hashlib,json,subprocess,sys
from pathlib import Path
source,destination,reports=map(Path,sys.argv[1:])
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-agent-map-trial.py')),str(source/'qemu-auth-agent.py'),str(destination/'qemu-auth-agent.py'),str(reports)],check=True)
p=destination/'qemu-auth-agent.py';original=p.read_bytes();text=original.decode('utf-8')
needle="print('JR_AUTH_AGENT_EXPERIMENT_COMPLETED native PAM controls passed; memory target not asserted',flush=True)"
if text.count(needle)!=1:raise ValueError('Original native completion changed')
probe="""assert environment.get(b'GTK_DEBUG')==b'icontheme','Expected only the per-agent icon diagnostic flag'
result=subprocess.run(['journalctl','-b','--no-pager','-o','cat','-n','1200','_PID='+str(pid),'_UID='+uid],capture_output=True,text=True,check=False,timeout=20)
print('JR_NATIVE_AGENT_ICON_JOURNAL_RETURN_CODE',result.returncode,flush=True)
print('JR_NATIVE_AGENT_ICON_JOURNAL_READ_ONLY_NOT_OPTIMIZATION',result.stdout[-131072:],result.stderr[-2000:],flush=True)
"""
updated=text.replace(needle,probe+needle);ast.parse(updated);p.write_text(updated,encoding='utf-8',newline='\n')
record=json.loads((reports/'fixture-provenance.json').read_text(encoding='utf-8'))
record['before_icon_journal_sha256']=hashlib.sha256(original).hexdigest();record['trial_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(reports/'icon-journal.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='read-only-map-fixture',tofile='read-only-icon-journal-fixture')),encoding='utf-8',newline='\n')
p=destination/'test-qemu.sh';original=(source/'test-qemu.sh').read_bytes()
if p.read_bytes()!=original:raise ValueError('Requires unchanged separate VM fixture')
text=original.decode('utf-8').replace('\r\n','\n');needle='PYPROFILE\nfi\n'
if text.count(needle)!=1:raise ValueError('Original agent profile setup changed')
addition="""sha256sum "$root/usr/bin/jr-lite-session" > /evidence/icon-debug-session-SHA256SUMS
python3 - "$root/usr/bin/jr-lite-session" <<'PYICONDEBUG'
from pathlib import Path
import sys
p=Path(sys.argv[1]);text=p.read_text();needle='    GDK_GL=disable lxpolkit &\\n'
if text.count(needle)!=1:raise ValueError('Review actual native agent launcher')
p.write_text(text.replace(needle,'    GDK_GL=disable GTK_DEBUG=icontheme lxpolkit &\\n'))
PYICONDEBUG
sha256sum "$root/usr/bin/jr-lite-session" >> /evidence/icon-debug-session-SHA256SUMS
"""
updated=text.replace(needle,needle+addition);p.write_text(updated,encoding='utf-8',newline='\n')
record['test_qemu']={'original_sha256':hashlib.sha256(original).hexdigest(),'trial_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
record['scope']='Disposable current-image native lxpolkit GTK_DEBUG=icontheme diagnostic only, plus read-only address-free page accounting and bounded current-agent journal. No icon/theme replacement, agent restart/binary/authentication/locking/kernel/Android/production changes. Original delayed wrong/modal/correct PAM, same PID, notification-independent existing full desktop metrics, shutdown/fsck retained. Debug builds may not support the flag; a functional job pass is not proof of useful icon tracing or optimization. Debug-run CPU/RSS is not a performance result.'
(reports/'test-qemu.sh.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='original-VM-fixture',tofile='agent-only-icon-debug')),encoding='utf-8',newline='\n')
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
