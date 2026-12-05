#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
arch=$(dpkg --print-architecture)
case "$arch" in
    arm64) emulator=qemu-system-aarch64; machine=virt; kernel_package=linux-image-arm64; serial=ttyAMA0; emulator_package=qemu-system-arm ;;
    amd64) emulator=qemu-system-x86_64; machine=q35; kernel_package=linux-image-amd64; serial=ttyS0; emulator_package=qemu-system-x86 ;;
    *) exit 1 ;;
esac
cd /out
sha256sum -c SHA256SUMS
apt-get update
apt-get install -y --no-install-recommends "$emulator_package" "$kernel_package" \
    initramfs-tools e2fsprogs plymouth plymouth-themes python3-pil xdotool
install -d /usr/share/plymouth/themes/jr
install -m 0644 /input/debian/plymouth/* /usr/share/plymouth/themes/jr/
printf '\nvirtio_gpu\n' >> /etc/initramfs-tools/modules
plymouth-set-default-theme -R jr
work=$(mktemp -d)
root=$work/root
mkdir "$root"
tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"
if [ -n "${JR_TEST_ATSPI_DIR:-}" ]; then
    # Explicit experiment only: preserve the rootfs archive and all kernel,
    # authentication and accessibility settings. Replace this exact matching
    # userspace daemon in the disposable disk; record both original hashes.
    [ "$JR_TEST_ATSPI_DIR" = /atspi-out ]
    test "$(dpkg-query --admindir="$root/var/lib/dpkg" -W -f='${Version}' at-spi2-core)" = "$(cat /atspi-out/atspi-version.txt)"
    sha256sum "$root/usr/libexec/at-spi2-registryd" /atspi-out/atspi-overlay/usr/libexec/at-spi2-registryd > /evidence/atspi-fixture-SHA256SUMS
    install -m 0755 /atspi-out/atspi-overlay/usr/libexec/at-spi2-registryd "$root/usr/libexec/at-spi2-registryd"
fi
kernel=$(ls -1 /boot/vmlinuz-* | sort -V | tail -1)
version=${kernel#/boot/vmlinuz-}
boot_initrd=(-initrd "/boot/initrd.img-$version")
if [ -n "${JR_TEST_KERNEL_DIR:-}" ]; then
    # Test only: a read-only mount from this same CI job, never a host/physical
    # installation. The rootfs archive and kernel source/config stay unchanged.
    [ "$arch" = arm64 ]
    [ "$JR_TEST_KERNEL_DIR" = /kernel-out ]
    kernel=/kernel-out/kernel-build/arch/arm64/boot/Image
    version=$(cat /kernel-out/kernel-version.txt)
    test -s "$kernel"
    test "$(dpkg-query --admindir="$root/var/lib/dpkg" -W -f='${Version}' libsystemd-shared)" = "$(cat /kernel-out/systemd-version.txt)"
    cp -a /kernel-out/systemd-overlay/usr/. "$root/usr/"
    cp -a /kernel-out/new-modules/lib/modules "$root/usr/lib/"
    # This candidate has built-in VirtIO/ext4 root support. Do not introduce
    # an unrelated Debian kernel's initramfs/module ABI into its boot test.
    boot_initrd=()
    # Diagnostic fixture only. The exact startup command and security policy
    # stay intact; retain Plymouth's own reason for its observed exit 69.
    install -d "$root/etc/systemd/system/plymouth-start.service.d"
    printf '[Service]\nExecStart=\nExecStart=/usr/sbin/plymouthd --debug --debug-file=/run/jr-plymouth-debug.log --mode=boot --pid-file=/run/plymouth/pid --attach-to-session\n' \
        > "$root/etc/systemd/system/plymouth-start.service.d/jr-diagnostic.conf"
fi
mkdir -p "$root/usr/lib/modules"
if [ -z "${JR_TEST_KERNEL_DIR:-}" ]; then
    cp -a "/lib/modules/$version" "$root/usr/lib/modules/"
fi
# Report the actual emulator package and selected kernel for controlled comparisons.
dpkg-query -W -f='${binary:Package}\t${Version}\n' "$emulator_package" "$kernel_package" 'linux-image-[0-9]*' > /evidence/test-stack-versions.tsv
sha256sum "$kernel" > /evidence/test-kernel-SHA256SUMS
# Random credentials belong only to this disposable virtual disk, never to the
# distributable rootfs, reports or uploaded artifacts.
python3 -c 'import secrets; print(secrets.token_hex(16))' > "$root/root/jr-ci-password"
chmod 600 "$root/root/jr-ci-password"
if [ "${JR_TEST_FIRST_USER:-0}" != 1 ]; then
# This temporary, isolated VM login is excluded from the distributable rootfs.
chroot "$root" useradd -m jr-test
if [ "${JR_TEST_APP_CENTER:-0}" = 1 ] || [ -n "${JR_TEST_AUTH_AGENT_PROFILE:-}" ] || [ "${JR_TEST_SETUP_VARIANT:-0}" = 1 ]; then chroot "$root" usermod -aG sudo jr-test; fi
# Desktop-cycle tests represent an existing account. The separate onboarding
# suite must qualify first-account creation and the full setup wizard.
install -d "$root/home/jr-test/.config/jr-os-lite"
printf '%s\n' '{"schema":1,"preferences":{"desktop":"lite","browser":"later","automatic_login":false,"performance":"maximum","updates":"manual"},"complete":true,"applied":[]}' > "$root/home/jr-test/.config/jr-os-lite/setup.json"
chown -R "$(chroot "$root" id -u jr-test):$(chroot "$root" id -g jr-test)" "$root/home/jr-test/.config"
install -m 0644 /input/debian/jr-lite.desktop "$root/usr/share/xsessions/"
install -m 0644 /input/debian/jr-gnome.desktop "$root/usr/share/xsessions/"
printf '%s\n' "${JR_TEST_MODE:-lite}" > "$root/etc/jr-test-mode"
printf 'jr-test:*\n' | chroot "$root" chpasswd -e
# Random throwaway password exists only in this disposable VM, never the rootfs
# archive. It exercises normal PAM password login after the first autologin.
printf 'jr-test:%s\n' "$(cat "$root/root/jr-ci-password")" | chroot "$root" chpasswd
cat > "$root/etc/gdm3/daemon.conf" <<EOF
[daemon]
WaylandEnable=false
AutomaticLoginEnable=true
AutomaticLogin=jr-test
RemoteLoginEnable=false
EOF
install -d "$root/var/lib/AccountsService/users"
printf '[User]\nSession=jr-%s\nXSession=jr-%s\nSystemAccount=false\n' \
    "${JR_TEST_MODE:-lite}" "${JR_TEST_MODE:-lite}" > "$root/var/lib/AccountsService/users/jr-test"
else
    # No pre-created human account or authentication bypass. Native GIS must
    # provision its administrator and authenticate through GDM itself.
    printf '[daemon]\nWaylandEnable=false\nRemoteLoginEnable=false\n' > "$root/etc/gdm3/daemon.conf"
fi
cp /usr/bin/xdotool "$root/usr/bin/"
find /usr/lib -name 'libxdo.so*' -exec cp -a --parents '{}' "$root" \;
install -m 0755 /input/debian/qemu-desktop-check "$root/usr/bin/"
install -m 0644 /input/debian/measure-session.py "$root/usr/bin/"
install -m 0644 /input/debian/qemu-user-command.py "$root/usr/bin/"
install -m 0644 /input/debian/qemu-session-switch.py "$root/usr/bin/"
install -m 0644 /input/debian/qemu-gdm-widget.py "$root/usr/bin/"
for component in qemu-accessible-widgets qemu-onboarding qemu-onboarding-resume qemu-setup-ui qemu-refresh-ui qemu-app-center qemu-auth-agent qemu-setup-variant qemu_probe; do
    install -m 0644 "/input/debian/$component.py" "$root/usr/bin/"
done
if [ "${JR_TEST_SETUP_VARIANT:-0}" = 1 ]; then touch "$root/etc/jr-test-setup-variant"; fi
if [ -n "${JR_TEST_AUTH_AGENT_PROFILE:-}" ]; then
    case "$JR_TEST_AUTH_AGENT_PROFILE" in baseline|software) ;; *) exit 1 ;; esac
    printf '%s\n' "$JR_TEST_AUTH_AGENT_PROFILE" > "$root/etc/jr-test-auth-agent"
    python3 - "$root/usr/bin/jr-lite-session" "$JR_TEST_AUTH_AGENT_PROFILE" <<'PYPROFILE'
from pathlib import Path
import sys
p=Path(sys.argv[1]);text=p.read_text()
stock='    lxpolkit &\n';software='    GDK_GL=disable lxpolkit &\n'
if text.count(stock)+text.count(software)!=1:raise RuntimeError('Unexpected actual Lite agent launcher')
# Explicit stock baseline exists only in the disposable comparison disk.
p.write_text(text.replace(software,stock) if sys.argv[2]=='baseline' else text.replace(stock,software))
PYPROFILE
fi
if [ "${JR_TEST_SWITCH:-0}" = 1 ]; then touch "$root/etc/jr-test-switch"; fi
if [ "${JR_TEST_APP_CENTER:-0}" = 1 ]; then touch "$root/etc/jr-test-app-center"; fi
if [ "${JR_TEST_SWITCH:-0}" = 1 ] || [ "${JR_TEST_FIRST_USER:-0}" = 1 ]; then
    # The shipped GDM profile locks toolkit-accessibility=false. Enable the
    # supported bridge only in this disposable automation fixture, retaining
    # every packaged profile fragment/lock and all PAM/authentication settings.
    # The distributable rootfs archive and production greeter are unchanged.
    # Debian's ExecStartPre generates /var/lib/gdm3/greeter-dconf-defaults
    # from this directory. A compiled upstream /usr/share file is not its
    # effective database (Debian patches 91/92 and generate-config).
    printf '[org/gnome/desktop/interface]\ntoolkit-accessibility=true\n' > "$root/usr/share/gdm/dconf/99-jr-accessibility-test"
fi
install -m 0644 /input/debian/qemu-desktop-check.service "$root/etc/systemd/system/"
systemctl --root="$root" enable qemu-desktop-check.service
if [ -n "${JR_TEST_KERNEL_DIR:-}" ]; then
    # Run the original positive/negative controls before the normal desktop
    # observer. A timer avoids ordering the graphical target behind its check.
    systemctl --root="$root" disable qemu-desktop-check.service
    install -m 0755 /input/kernel/qemu-security-check "$root/usr/bin/"
    install -m 0755 /kernel-out/jr-mount-probe /kernel-out/jr-test-mount-compat "$root/usr/bin/"
    install -d "$root/usr/lib/jr-kernel-tests"
    install -m 0644 /kernel-out/jr-probe-signed.ko "$root/usr/lib/jr-kernel-tests/signed.ko"
    install -m 0644 /kernel-out/jr-probe-unsigned.ko "$root/usr/lib/jr-kernel-tests/unsigned.ko"
    printf '[Unit]\nAfter=graphical.target\n[Service]\nType=oneshot\nExecStart=/usr/bin/qemu-security-check\n' > "$root/etc/systemd/system/jr-candidate-check.service"
    printf '[Timer]\nOnBootSec=20\nUnit=jr-candidate-check.service\n[Install]\nWantedBy=timers.target\n' > "$root/etc/systemd/system/jr-candidate-check.timer"
    systemctl --root="$root" enable jr-candidate-check.timer
fi
network=(-nic none)
if [ "${JR_TEST_APP_CENTER:-0}" = 1 ]; then
    network=(-netdev user,id=jr-net -device virtio-net-pci,netdev=jr-net,romfile=)
    printf 'nameserver 10.0.2.3\n' > "$root/etc/resolv.conf"
fi
if [ "${JR_TEST_FIRST_USER:-0}" = 1 ]; then
    # Require the actual deployed CPU-rendered native account launcher. Do not
    # replace it in the test disk or synthesize successful account creation.
    python3 - "$root/usr/share/applications/gnome-initial-setup.desktop" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);text=p.read_text()
if text.count('Exec=env GSK_RENDERER=cairo /usr/libexec/gnome-initial-setup\n')!=1:
    raise RuntimeError('Deployed native software-rendering setup launcher missing')
PY
    printf 'Native GIS GTK4 client renderer: cairo, actual deployed launcher; GNOME/Mutter defaults preserved\n' > /evidence/first-account-renderer.txt
    install -d "$root/etc/systemd/system/qemu-desktop-check.service.d"
    printf '[Service]\nExecStart=\nExecStart=/usr/bin/python3 -B /usr/bin/qemu-onboarding.py\nStandardOutput=tty\nStandardError=tty\nTTYPath=/dev/%s\n' "$serial" > "$root/etc/systemd/system/qemu-desktop-check.service.d/onboarding.conf"
    # Direct-kernel QEMU boot needs no PXE option ROM. Debian's minimal ARM
    # emulator package does not ship efi-virtio.rom; do not add firmware merely
    # for an unused virtual-network boot path.
    network=(-netdev user,id=jr-net -device virtio-net-pci,netdev=jr-net,romfile=)
    printf 'nameserver 10.0.2.3\n' > "$root/etc/resolv.conf"
fi
# The test service owns the emulated serial output. A concurrent agetty can
# vhangup/reset that same TTY and signal probes while they write their samples.
# This fixture-only mask leaves the archived rootfs and its consoles unchanged.
systemctl --root="$root" mask "serial-getty@$serial.service"
truncate -s 6G "$work/root.ext4"
mkfs.ext4 -q -F -d "$root" "$work/root.ext4"
set +e
guest_timeout=900; capture_interval=2
# Candidate Plymouth diagnostics stream to this disposable serial console.
# The ineffective virtual mode hint was removed; no physical FIT arguments
# or kernel security policy are changed by this fixture.
reboot_policy=(-no-reboot)
if [ "${JR_TEST_SWITCH:-0}" = 1 ]; then guest_timeout=1800; capture_interval=4; fi
if [ "${JR_TEST_APP_CENTER:-0}" = 1 ]; then guest_timeout=1500; capture_interval=5; fi
if [ -n "${JR_TEST_AUTH_AGENT_PROFILE:-}" ]; then guest_timeout=600; capture_interval=3; fi
if [ "${JR_TEST_FIRST_USER:-0}" = 1 ]; then guest_timeout=1200; capture_interval=3; reboot_policy=(); fi
if [ "${JR_TEST_SETUP_VARIANT:-0}" = 1 ]; then guest_timeout=1500; capture_interval=3; reboot_policy=(); fi
timeout "$guest_timeout" env JR_CAPTURE_INTERVAL="$capture_interval" python3 -B /input/debian/capture-boot.py "$emulator" -machine "$machine" -cpu max -accel tcg -smp 2 -m 3072 \
    -vnc 127.0.0.1:0 -serial stdio -monitor none "${network[@]}" "${reboot_policy[@]}" \
    -device virtio-gpu-pci,xres=1920,yres=1080 \
    -drive "file=$work/root.ext4,format=raw,if=virtio" \
    -kernel "$kernel" "${boot_initrd[@]}" \
    -append "root=/dev/vda rw console=tty0 console=$serial splash plymouth.ignore-serial-consoles ${JR_TEST_KERNEL_DIR:+plymouth.debug=stream:/dev/$serial}" | tee "$work/boot.log" /evidence/boot.log
rc=${PIPESTATUS[0]}
set -e
test "$rc" -eq 0
if [ -n "${JR_TEST_KERNEL_DIR:-}" ]; then
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_KERNEL_SECURITY_READY
    ! grep -q 'JR_KERNEL_SECURITY_FAILED\|Kernel panic' "$work/boot.log"
    e2fsck -fn "$work/root.ext4"
fi
if [ "${JR_TEST_FIRST_USER:-0}" = 1 ]; then
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_FIRST_ACCOUNT_AND_SETUP_PASSED
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_SETUP_AUTHENTICATED_REBOOT_PERSISTENCE_PASSED
    e2fsck -fn "$work/root.ext4"
    debugfs -R 'cat /home/jr-test/.config/jr-os-lite/setup.json' "$work/root.ext4" 2>/dev/null | python3 -c 'import json,sys; assert json.load(sys.stdin)["complete"] is True; print("JR_SETUP_ON_DISK_AFTER_SHUTDOWN_PASSED")'
else
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_DEBIAN_DESKTOP_READY
fi
if [ "${JR_TEST_SWITCH:-0}" = 1 ]; then
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_SESSION_SWITCHES_PASSED
fi
if [ "${JR_TEST_APP_CENTER:-0}" = 1 ]; then
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED
    e2fsck -fn "$work/root.ext4"
fi
if [ -n "${JR_TEST_AUTH_AGENT_PROFILE:-}" ]; then
    tr -d '\r' < "$work/boot.log" | grep -Fx 'JR_AUTH_AGENT_EXPERIMENT_COMPLETED native PAM controls passed; memory target not asserted'
    e2fsck -fn "$work/root.ext4"
fi

if [ "${JR_TEST_SETUP_VARIANT:-0}" = 1 ]; then
    grep -q '^JR_OPTIONAL_AUTOLOGIN_REBOOT_LOCK_PASSED ' "$work/boot.log"
    e2fsck -fn "$work/root.ext4"
    debugfs -R 'cat /home/jr-test/.config/jr-os-lite/setup.json' "$work/root.ext4" 2>/dev/null | python3 -c 'import json,sys; r=json.load(sys.stdin); assert r["complete"] is True and r["preferences"]["automatic_login"] is True; print("JR_OPTIONAL_SETUP_ON_DISK_PASSED")'
fi
