#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm linux-image-arm64 \
    initramfs-tools cgpt python3
cd /out
sha256sum -c IMAGE-SHA256SUMS
before=$(sha256sum jr-obiwan-external.img)
kernel=$(ls -1 /boot/vmlinuz-* | sort -V | tail -1)
version=${kernel#/boot/vmlinuz-}
root_uuid=$(cgpt show -i 3 -u jr-obiwan-external.img | tr 'A-F' 'a-f')
log=$(mktemp)
set +e
# Direct boot of the generic kernel tests the GPT disk/rootfs only.
# Snapshot mode keeps the external candidate bytes untouched.
timeout 120 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 1536 \
    -display none -serial stdio -monitor none -nic none -no-reboot \
    -drive file=/out/jr-obiwan-external.img,format=raw,if=virtio,snapshot=on \
    -kernel "$kernel" -initrd "/boot/initrd.img-$version" \
    -append "root=PARTUUID=$root_uuid ro console=ttyAMA0 systemd.unit=multi-user.target systemd.journald.forward_to_console=1" \
    > "$log" 2>&1
rc=$?
set -e
cat "$log"
test "$rc" -eq 124
grep -q 'Debian GNU/Linux 13' "$log"
grep -q 'Reached target .*Multi-User System' "$log"
! grep -q 'Kernel panic' "$log"
! grep -q 'Read-only file system' "$log"
! grep -q 'Failed to start .*systemd-logind' "$log"
grep -q 'Started .*User Login Management' "$log"
test "$(sha256sum jr-obiwan-external.img)" = "$before"
cp "$log" /out/candidate-qemu.log
chmod 0644 /out/candidate-qemu.log
python3 - "$log" <<'PY' > /out/candidate-qemu-result.json
import json, pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors='replace')
text = re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', text)
failures = sorted(set(line.strip() for line in text.splitlines() if 'Failed to start' in line))
print(json.dumps({'generic_kernel_gpt_rootfs_startup': True,
                  'candidate_file_unchanged': True,
                  'service_failures': failures,
                  'service_health_qualified': False,
                  'scope': 'Generic virtual machine startup only; vendor modules do not match the generic test kernel. No MT8189 FIT execution.'}, indent=2))
PY
printf 'JR_GPT_ROOTFS_QEMU_VERIFIED\n'
