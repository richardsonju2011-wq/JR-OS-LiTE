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
