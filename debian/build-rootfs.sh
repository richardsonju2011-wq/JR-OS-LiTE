#!/bin/bash
set -euo pipefail

# Run inside the pinned Debian ARM64 build container with a fresh output folder.
arch=$(dpkg --print-architecture)
[ "$arch" = "${JR_BUILD_ARCH:-arm64}" ]
[ -d /out ] && [ -w /out ]
archive="jr-os-lite-$arch.tar.gz"
test ! -e "/out/$archive"
export DEBIAN_FRONTEND=noninteractive LC_ALL=C
# The package inventory records the exact versions obtained from the signed mirror.
# Supply a UTC Debian snapshot stamp to restore matching inputs for repeat builds.
if [ -n "${JR_DEBIAN_SNAPSHOT:-}" ]; then
    printf '%s\n' "$JR_DEBIAN_SNAPSHOT" | grep -Eq '^[0-9]{8}T[0-9]{6}Z$'
    cp /etc/apt/sources.list.d/debian.sources /tmp/jr-debian.sources
    {
        printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ trixie main\n' "$JR_DEBIAN_SNAPSHOT"
        printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ trixie-updates main\n' "$JR_DEBIAN_SNAPSHOT"
        printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/%s/ trixie-security main\n' "$JR_DEBIAN_SNAPSHOT"
    } > /etc/apt/sources.list
    rm /etc/apt/sources.list.d/debian.sources
fi
apt-get -o Acquire::Retries=2 update
xargs -r apt-get install -y --no-install-recommends < /input/debian/packages.txt
if [ -n "${JR_DEBIAN_SNAPSHOT:-}" ]; then
    mv /tmp/jr-debian.sources /etc/apt/sources.list.d/debian.sources
    rm /etc/apt/sources.list
fi

install -d /usr/share/jr-os-lite /usr/lib/systemd/user /usr/share/xsessions
for component in desktop installer inspect_image android_runtime android_emulator android_apps build_metadata shell desktop_mode; do
    install -m 0644 "/input/scripts/$component.py" /usr/share/jr-os-lite/
done
install -m 0755 /input/debian/jr-debian-session /usr/bin/jr-debian-session
install -m 0755 /input/debian/jr-debian-session /usr/bin/jr-lite-session
install -m 0755 /input/debian/jr-mode-session /input/debian/jr-gnome-session /usr/bin/
install -m 0644 /input/debian/jr-desktop.service /usr/lib/systemd/user/
# Preserve package-managed upstream entries outside the display manager's search
# paths. JR's selector must also be the fallback for a genuinely new account;
# modern GDM does not implement the obsolete daemon/DefaultSession setting.
for directory in xsessions wayland-sessions; do
    install -d "/usr/share/jr-os-lite/upstream-sessions/$directory"
    for entry in /usr/share/"$directory"/*.desktop; do
        [ -f "$entry" ] || continue
        dpkg-divert --local --rename --divert "/usr/share/jr-os-lite/upstream-sessions/$directory/$(basename "$entry")" --add "$entry"
    done
done
install -m 0644 /input/debian/jr-os-lite.desktop /usr/share/xsessions/
# GDM is required for GNOME's authenticated lock screen. Production never
# enables autologin; the QEMU harness configures that only in its disposable copy.
printf '/usr/sbin/gdm3\n' > /etc/X11/default-display-manager
ln -sfn /usr/lib/systemd/system/gdm.service /etc/systemd/system/display-manager.service
printf '[daemon]\nRemoteLoginEnable=false\n' > /etc/gdm3/daemon.conf
install -d /usr/share/applications
install -m 0644 /input/debian/jr-android.desktop /usr/share/applications/
install -m 0644 /input/debian/jr-settings.desktop /usr/share/applications/
install -m 0644 /input/debian/jr-welcome.desktop /usr/share/applications/
install -d /usr/share/backgrounds/jr
install -m 0644 /input/debian/jr-wallpaper.svg /usr/share/backgrounds/jr/
install -d /usr/share/plymouth/themes/jr
install -m 0644 /input/debian/plymouth/* /usr/share/plymouth/themes/jr/
plymouth-set-default-theme jr
install -d /usr/share/themes/JR/openbox-3
install -m 0644 /input/debian/openbox-theme/themerc /usr/share/themes/JR/openbox-3/
python3 -B /input/debian/configure-openbox.py
passwd -l root
: > /etc/machine-id
ln -sfn /etc/machine-id /var/lib/dbus/machine-id
apt-get clean

dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' |
    sort > /out/packages.tsv
printf '%s\n' "${JR_DEBIAN_SNAPSHOT:-signed-stable-mirror}" > /out/package-source.txt
# POSIX archive preserves numeric owners, permissions and links. Omit container
# mounts and transient package state. Keep directory entries needed by Linux.
tar -C / --one-file-system --sort=name --numeric-owner --format=gnu \
    --mtime="@${SOURCE_DATE_EPOCH:-1796083200}" \
    --exclude='./out' --exclude='./input' --exclude='./.dockerenv' \
    --exclude='./dev/*' --exclude='./proc/*' --exclude='./sys/*' --exclude='./run/*' \
    --exclude='./tmp/*' --exclude='./var/tmp/*' --exclude='./var/log/*' \
    --exclude='./var/lib/apt/lists/*' --exclude='./var/cache/apt/*' \
    --exclude='./etc/resolv.conf' --exclude='./etc/hostname' --exclude='./etc/hosts' \
    --exclude='./var/cache/ldconfig/*' --exclude='./var/cache/fontconfig/*' \
    -cf - . | gzip -n -1 > "/out/$archive"
(cd /out && sha256sum "$archive" packages.tsv package-source.txt > SHA256SUMS)
