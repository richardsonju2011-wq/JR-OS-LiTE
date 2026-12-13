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
# The minimal base did not carry HTTPS trust roots. Install Debian's reviewed
# CA bundle; never bypass TLS verification for store screenshots or downloads.
test -s /etc/ssl/certs/ca-certificates.crt
printf 'JR_TRUSTED_CA_CERTIFICATES %s\n' "$(grep -c 'BEGIN CERTIFICATE' /etc/ssl/certs/ca-certificates.crt)"
if [ -f /opt/jr-build-atspi/runtime.json ]; then
    python3 -B /input/debian/install-atspi-compat.py
elif [ "${JR_ATSPI_STOCK_EXPERIMENT:-0}" = 1 ]; then
    printf 'JR_ATSPI_STOCK_EXPERIMENT: stock archive only; runtime overlay qualification remains separate\n'
else
    printf 'Use the pinned prepared rootfs builder; matching userspace compatibility component is missing\n' >&2
    exit 1
fi
if [ -n "${JR_DEBIAN_SNAPSHOT:-}" ]; then
    mv /tmp/jr-debian.sources /etc/apt/sources.list.d/debian.sources
    rm /etc/apt/sources.list
fi

install -d /usr/share/jr-os-lite /usr/lib/systemd/user /usr/share/xsessions
for component in desktop installer inspect_image android_runtime android_emulator android_apps build_metadata shell desktop_mode package_policy app_center app_center_lifecycle repository_refresh first_setup; do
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
# Keep jr-os-lite alphabetically first for an account with no saved session.
# GDM's native session type, rather than an X11 child, starts GNOME Wayland.
install -d /usr/share/wayland-sessions
install -m 0644 /input/debian/jr-gnome.desktop /usr/share/wayland-sessions/jr-wayland.desktop
# GDM is required for GNOME's authenticated lock screen. Production never
# enables autologin; the QEMU harness configures that only in its disposable copy.
printf '/usr/sbin/gdm3\n' > /etc/X11/default-display-manager
ln -sfn /usr/lib/systemd/system/gdm.service /etc/systemd/system/display-manager.service
printf '[daemon]\nRemoteLoginEnable=false\n' > /etc/gdm3/daemon.conf
install -d /usr/share/applications
install -m 0644 /input/debian/jr-android.desktop /usr/share/applications/
install -m 0644 /input/debian/jr-settings.desktop /usr/share/applications/
install -m 0644 /input/debian/jr-welcome.desktop /usr/share/applications/
install -m 0644 /input/debian/jr-app-center.desktop /usr/share/applications/
# Use JR's guarded entry instead of an alternate launcher that can leave a
# background Software monitor. Installed-application search remains native.
if [ -f /usr/share/applications/org.gnome.Software.desktop ]; then
    install -d /usr/share/jr-os-lite/upstream-applications
    dpkg-divert --local --rename --divert /usr/share/jr-os-lite/upstream-applications/org.gnome.Software.desktop --add /usr/share/applications/org.gnome.Software.desktop
    printf '[Desktop Entry]\nType=Application\nName=Software\nNoDisplay=true\nExec=/usr/bin/gnome-software\nIcon=org.gnome.Software\n' > /usr/share/applications/org.gnome.Software.desktop
fi
for provider in /usr/share/gnome-shell/search-providers/*.ini; do
    [ -f "$provider" ] || continue
    if grep -q '^DesktopId=org.gnome.Software.desktop$' "$provider"; then
        install -d /usr/share/jr-os-lite/upstream-search-providers
        dpkg-divert --local --rename --divert "/usr/share/jr-os-lite/upstream-search-providers/$(basename "$provider")" --add "$provider"
    fi
done
install -m 0644 /input/debian/jr-setup-settings.desktop /usr/share/applications/
install -m 0644 /input/debian/jr-first-setup.desktop /etc/xdg/autostart/
install -d /usr/share/jr-os-lite/setup-previews
install -m 0644 /input/debian/setup-previews/* /usr/share/jr-os-lite/setup-previews/
install -m 0644 /input/debian/90-jr-software.gschema.override /usr/share/glib-2.0/schemas/
glib-compile-schemas --strict /usr/share/glib-2.0/schemas
install -m 0644 /input/debian/52jr-manual-updates /etc/apt/apt.conf.d/
install -d /etc/gnome-initial-setup /usr/share/jr-os-lite/upstream-autostart
install -m 0644 /input/debian/initial-setup-vendor.conf /etc/gnome-initial-setup/vendor.conf
# Start Software only on demand; JR replaces existing-user onboarding. GDM's
# separate native first-account provisioning session is retained.
for entry in /etc/xdg/autostart/*.desktop; do
    if grep -Eq 'Exec=.*(gnome-software|gnome-initial-setup.*existing-user|lxpolkit)' "$entry"; then
        dpkg-divert --local --rename --divert "/usr/share/jr-os-lite/upstream-autostart/$(basename "$entry")" --add "$entry"
        printf '[Desktop Entry]\nType=Application\nHidden=true\n' > "$entry"
    fi
done
# This specific upstream unit runs only --existing-user (and explicitly
# conflicts with the separate first-account initial-setup session). JR owns
# existing-user preferences; native first-account creation stays available.
systemctl --global mask gnome-initial-setup-first-login.service
python3 -B /input/debian/configure-initial-setup.py
python3 -B /input/scripts/package_policy.py --configure-rootfs
python3 -B /input/debian/test-package-policy.py
python3 -B /input/debian/configure-packagekit.py
# Brand the Debian base without changing its ABI/repository identity. Preserve
# upstream metadata through a diversion so base-files updates retain JR branding.
dpkg-divert --local --rename --divert /usr/lib/os-release.debian --add /usr/lib/os-release
cat > /usr/lib/os-release <<'EOF'
PRETTY_NAME="JR OS Lite Build 020 RC1 (Debian 13)"
NAME="JR OS Lite"
VERSION_ID="13"
VERSION="13 (Build 020 RC1)"
ID=debian
ID_LIKE=debian
HOME_URL="https://github.com/richardsonju2011-wq/JR-OS-LiTE"
EOF
install -d /usr/share/backgrounds/jr
install -m 0644 /input/debian/jr-wallpaper.svg /usr/share/backgrounds/jr/
install -d /usr/share/plymouth/themes/jr
install -m 0644 /input/debian/plymouth/* /usr/share/plymouth/themes/jr/
plymouth-set-default-theme jr
install -d /usr/share/themes/JR/openbox-3
install -m 0644 /input/debian/openbox-theme/themerc /usr/share/themes/JR/openbox-3/
python3 -B /input/debian/configure-openbox.py
passwd -l root
# Freeze only the seven locked package-created service-account dates. This
# build-only tool preserves the qualified credential/policy bytes and does not
# export SOURCE_DATE_EPOCH into package scripts or runtime account creation.
python3 -B /input/debian/normalize-build-account-dates.py --root /
: > /etc/machine-id
ln -sfn /etc/machine-id /var/lib/dbus/machine-id
apt-get clean
# Restore the normal binary metadata cache only after package construction.
# Keep source-cache disabling and cleanup hooks unchanged; no cache is baked in.
install -m 0644 /input/debian/zz-jr-metadata-cache /etc/apt/apt.conf.d/
apt-config shell CACHE Dir::Cache::pkgcache | grep -Fx "CACHE='/var/cache/apt/pkgcache.bin'"

dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' |
    sort > /out/packages.tsv
printf '%s\n' "${JR_DEBIAN_SNAPSHOT:-signed-stable-mirror}" > /out/package-source.txt
# Verify the exact image-layer policies before omitting them from the runtime.
# Keep the disposable builder policy intact while restoring normal dpkg fsync
# and package-driven service actions in the installed OS.
python3 -B /input/scripts/build_runtime_policy.py --root / --report /out/runtime-policy-review.json
# POSIX archive preserves numeric owners, permissions and links. Omit container
# mounts and transient package state. Keep directory entries needed by Linux.
tar -C / --one-file-system --sort=name --numeric-owner --format=gnu \
    --mtime="@${SOURCE_DATE_EPOCH:-1796083200}" \
    --exclude='./out' --exclude='./input' --exclude='./.dockerenv' \
    --exclude='./opt/jr-build-atspi' \
    --exclude='./etc/dpkg/dpkg.cfg.d/docker-apt-speedup' --exclude='./usr/sbin/policy-rc.d' \
    --exclude='./dev/*' --exclude='./proc/*' --exclude='./sys/*' --exclude='./run/*' \
    --exclude='./tmp/*' --exclude='./var/tmp/*' --exclude='./var/log/*' \
    --exclude='./var/lib/apt/lists/*' --exclude='./var/cache/apt/*' \
    --exclude='./etc/resolv.conf' --exclude='./etc/hostname' --exclude='./etc/hosts' \
    --exclude='./var/cache/ldconfig/*' --exclude='./var/cache/fontconfig/*' \
    -cf - . | gzip -n -1 > "/out/$archive"
(cd /out && sha256sum "$archive" packages.tsv package-source.txt > SHA256SUMS)

# Report-only streaming metadata permits cross-run diagnosis without releasing images.
python3 -B /input/scripts/rootfs_manifest.py "/out/$archive" /out/rootfs-manifest.jsonl
