#!/bin/bash
set -euo pipefail

# Run only inside the disposable Gentoo CI container.
repo=/var/db/repos/jr-test
package=$repo/chromeos-base/jr-os-lite
mkdir -p "$repo/profiles/jr" "$repo/metadata" "$package/files"
printf 'jr-test\n' > "$repo/profiles/repo_name"
printf 'chromeos-base\n' > "$repo/profiles/categories"
printf '7\n' > "$repo/profiles/jr/eapi"
printf 'masters =\nthin-manifests = true\n' > "$repo/metadata/layout.conf"
ln -sfn "$repo/profiles/jr" /etc/portage/make.profile
PORTAGE_REPOSITORIES="$(printf '[DEFAULT]\nmain-repo = jr-test\n[jr-test]\nlocation = %s\n' "$repo")"
export PORTAGE_REPOSITORIES
cp /input/chromiumos/jr-os-lite-0.0.3.ebuild "$package/"
cp /input/chromiumos/jr-desktop.conf /input/chromiumos/jr-session "$package/files/"
cp /input/scripts/{desktop,installer,inspect_image,android_runtime,android_apps}.py "$package/files/"

ebuild "$package/jr-os-lite-0.0.3.ebuild" manifest package

image=/var/tmp/portage/chromeos-base/jr-os-lite-0.0.3/image
test -x "$image/usr/bin/jr-session"
cmp "$package/files/jr-desktop.conf" "$image/etc/init/jr-desktop.conf"
for asset in "$package/files/"*.py; do
    cmp "$asset" "$image/usr/share/jr-os-lite/${asset##*/}"
done
sh -n "$image/usr/bin/jr-session"
printf 'Portage built the JR payload on %s\n' "$(uname -m)"
binary=$(find "$(portageq envvar PKGDIR)" -type f \( -name '*.gpkg.tar' -o -name '*.tbz2' \) -print -quit)
test -n "$binary"
sha256sum "$binary"
