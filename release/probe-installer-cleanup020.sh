#!/bin/bash
# Diagnostic disposable staged root only. No disk targets or policy overrides.
set -euo pipefail
test -f /.dockerenv
sed '/^# Preserve JR/,$d' /input/release/build-live-amd64.sh > /tmp/jr-live-package-stage.sh
bash /tmp/jr-live-package-stage.sh > /evidence/package-stage.log 2>&1
root=/out/live-work/root
chroot "$root" dpkg-query -W -f='${Package}\t${Version}\t${db:Status-Status}\n' > /evidence/package-state.tsv
cp "$root/etc/apt/preferences.d/99-jr-compatibility" /evidence/protected-preferences.txt
# Native package module uses the ordinary configured APT sources, not the
# temporary snapshot override used to assemble the live tree.
set +e
chroot "$root" apt-get --simulate --purge -q -y remove live-boot live-config live-config-systemd live-tools calamares calamares-settings-debian > /evidence/original-cleanup.log 2>&1
status=$?
set -e
printf '%s\n' "$status" > /evidence/original-cleanup-status.txt
cat /evidence/original-cleanup.log
printf 'Original cleanup diagnostic exit: %s\n' "$status"

# Actual configured repair must remove its intended packages successfully;
# simulation alone is not qualification of maintainer scripts or policy.
python3 - "$root" <<'PYCODE'
import json,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1])
config=json.loads((root/'etc/calamares/modules/packages.conf').read_text())
names=config['operations'][0]['remove']
assert names==['live-boot','live-boot-initramfs-tools','calamares','calamares-settings-debian']
policy=json.loads((root/'usr/share/jr-os-lite/package-policy.json').read_text())
protected=sorted(policy['protected_versions'])
def state(names):
 return subprocess.check_output(['chroot',str(root),'dpkg-query','-W','-f=${Package} ${Version} ${db:Status-Status}\\n',*names],text=True)
before=state(protected)
assert all(line.endswith(' installed') for line in state(names).splitlines())
for mode in (['--simulate'],[]):
 result=subprocess.run(['chroot',str(root),'apt-get',*mode,'--purge','-q','-y','remove',*names],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 path=Path('/evidence')/('repaired-cleanup-simulation.log' if mode else 'repaired-cleanup-actual.log')
 path.write_text(result.stdout)
 print(result.stdout,flush=True)
 assert result.returncode==0,result.returncode
assert state(protected)==before,'Protected package state changed'
for name in names:
 result=subprocess.run(['chroot',str(root),'dpkg-query','-W','-f=${db:Status-Status}',name],capture_output=True,text=True)
 assert result.stdout.strip() not in ('installed','config-files'),(name,result.stdout)
assert (root/'etc/apt/preferences.d/99-jr-compatibility').read_bytes()==Path('/evidence/protected-preferences.txt').read_bytes()
Path('/evidence/repaired-cleanup-result.json').write_text(json.dumps({'actual_cleanup':True,'removed':names,'protected_state_unchanged':True,'policy_unchanged':True,'full_installation_qualified':False},indent=2)+'\n')
PYCODE
