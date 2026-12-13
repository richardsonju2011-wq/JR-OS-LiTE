#!/bin/bash
# Private installed disk only: actual BIOS boot, no -kernel or source disk.
set -euo pipefail
test -f /.dockerenv
test "$#" -eq 2
image=$1; work=$2
test -f "$image"
test ! -L "$image"
install_firmware_args=()
case "${JR_INSTALL_FIRMWARE:-bios}" in
    bios) ;;
    uefi) test -f /usr/share/OVMF/OVMF_CODE_4M.fd
          install_firmware_args=(-drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd)
          sha256sum /usr/share/OVMF/OVMF_CODE_4M.fd > /evidence/installed-OVMF-SHA256SUMS ;;
    *) exit 1 ;;
esac

for capture in installer-copied installer-restarted; do
mkdir "/evidence/$capture"
# QEMU normally removes its monitor socket; remove only the prior private
# endpoint after its successful natural process exit, if one remains.
test ! -e /tmp/jr-boot-qmp.sock || test -S /tmp/jr-boot-qmp.sock
rm -f -- /tmp/jr-boot-qmp.sock
JR_CAPTURE_SUBDIR="$capture" JR_CAPTURE_INTERVAL=3 timeout 600 \
    python3 -B /product/debian/capture-boot.py qemu-system-x86_64 \
    -machine q35 -cpu max -accel tcg -smp 2 -m 3072 -boot c -no-reboot \
    "${install_firmware_args[@]}" \
    -vnc 127.0.0.1:0 -serial stdio -monitor none -nic none \
    -device virtio-gpu-pci,xres=1920,yres=1080 \
    -fw_cfg "name=opt/jr-test-password,file=$work/root/root/jr-ci-password" \
    -drive "file=$image,format=raw,if=virtio" | tee "/evidence/$capture/boot.log"
tr -d '\r' < "/evidence/$capture/boot.log" | grep -Fx JR_ACTUAL_INSTALLED_GDM_ACCOUNT_READY
! grep -q JR_ACTUAL_INSTALLED_GDM_ACCOUNT_FAILED "/evidence/$capture/boot.log"
tr -d '\r' < "/evidence/$capture/boot.log" | grep -Fx JR_ACTUAL_INSTALLED_PASSWORD_LOGIN_PASSED
done
sha256sum "$image" > /evidence/installed-target-after-boot-SHA256SUMS
python3 - <<'PY'
import json
from pathlib import Path
text=Path('/evidence/boot.log').read_text(errors='replace')
record=json.JSONDecoder().raw_decode(text.split('JR_NATIVE_INSTALL_RESULT ',1)[1].lstrip())[0]
identities=[]
for folder in ('installer-copied','installer-restarted'):
 lines=(Path('/evidence')/folder/'boot.log').read_text().splitlines()
 row=next(line.split('JR_INSTALLED_AUTH_IDENTITY ',1)[1] for line in lines if 'JR_INSTALLED_AUTH_IDENTITY ' in line)
 identities.append(json.loads(row))
first,second=identities
assert first['boot_id']!=second['boot_id'],'No actual new kernel boot'
assert first['machine_id']==second['machine_id'] and len(first['machine_id'])==32
assert first['uid']==second['uid']
assert second['previous_mode']==second['selected_mode']=='lite'
assert second['sentinel_preexisted'] is True
Path('/evidence/installed-cold-restart-result.json').write_text(json.dumps({
 'actual_installed_disk_power_cycle':True,'authenticated_both_boots':True,
 'identity_and_user_file_persisted':True,'identities':identities,
 'guest_initiated_reboot_qualified':False},indent=2)+'\n')

assert record['actual_native_installation'] is True
Path('/evidence/actual-install-result.json').write_text(json.dumps(record,indent=2)+'\n')
Path('/evidence/installed-auth-result.json').write_text(json.dumps({
 'native_wrong_password_rejected':True,'native_correct_password_desktop':True,
 'session':'explicitly selected JR Lite Xorg','automatic_login':False,
 'production_default_wayland_qualified':False,'physical_hardware':False},indent=2)+'\n')

PY
sfdisk --json "$image" > /evidence/installed-partitions.json
python3 - "$image" "$work/installed-root-check.ext4" <<'PY'
import json,os,subprocess,sys
from pathlib import Path
image,output=map(Path,sys.argv[1:])
assert image.is_file() and not image.is_symlink() and not output.exists()
table=json.loads(subprocess.check_output(['sfdisk','--json',str(image)]))['partitiontable']
assert table.get('sectorsize',512)==512
roots=[p for p in table['partitions'] if p['type'].lower() in ('83','0fc63daf-8483-4772-8e79-3d69d8477de4')]
assert len(roots)==1,'Ambiguous installed Linux root partition'
if os.environ.get('JR_INSTALL_FIRMWARE','bios')=='uefi':
    assert table['label']=='gpt'
    esps=[p for p in table['partitions'] if p['type'].lower()=='c12a7328-f81f-11d2-ba4b-00a0c93ec93b']
    assert len(esps)==1
    esp=esps[0];assert (esp['start']+esp['size'])*512<=image.stat().st_size
    fat=output.with_suffix('.fat32');assert not fat.exists()
    subprocess.run(['dd','if='+str(image),'of='+str(fat),'bs=4M','skip='+str(esp['start']*512),
                    'count='+str(esp['size']*512),'iflag=skip_bytes,count_bytes','conv=sparse','status=none'],check=True)
    result=subprocess.run(['/usr/sbin/fsck.fat','-n',str(fat)],check=True,text=True,capture_output=True)
    Path('/evidence/installed-esp-fsck.log').write_text(result.stdout+result.stderr)
p=roots[0]
subprocess.run(['dd','if='+str(image),'of='+str(output),'bs=4M','skip='+str(p['start']*512),
                'count='+str(p['size']*512),'iflag=skip_bytes,count_bytes','conv=sparse','status=none'],check=True)
PY
e2fsck -fn "$work/installed-root-check.ext4" 2>&1 | tee /evidence/installed-fsck.log
printf '%s  %s\n' 9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996 /installer-iso/JR-OS-LiTE-x86_64.iso | sha256sum -c -
printf '%s\n' 'Actual installed firmware/GRUB/GDM/account/fsck gate passed. Instrumented virtual disk only; explicitly selected Xorg JR Lite native password login qualified; cold restart authenticated; default Wayland/session, EFI, guest-initiated reboot, failure/retry and physical qualification remain open.' > /evidence/installed-qualification.txt
