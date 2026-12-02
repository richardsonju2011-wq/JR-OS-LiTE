#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive DEB_BUILD_OPTIONS='nocheck nodoc' DEB_BUILD_PROFILES='nocheck nodoc noudeb'
export SOURCE_DATE_EPOCH=1796083200
cd /out
# All installation happens in this disposable CI container, never on the host.
stamp=20261130T000000Z
rm /etc/apt/sources.list.d/debian.sources
for suite in trixie trixie-updates; do
    printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ %s main\n' "$stamp" "$suite"
    printf 'deb-src [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ %s main\n' "$stamp" "$suite"
done > /etc/apt/sources.list
printf 'deb-src [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/%s/ trixie-security main\n' "$stamp" >> /etc/apt/sources.list
apt-get -o Acquire::Retries=2 update
apt-get install -y --no-install-recommends build-essential dpkg-dev git ca-certificates curl
cc -O2 -Wall -Wextra -Werror -static /input/kernel/test-mount-compat.c -o /out/jr-test-mount-compat
version=257.13-1~deb13u1
apt-get build-dep -y --no-install-recommends --build-profiles=nocheck,nodoc,noudeb "systemd=$version"
mkdir systemd-build
cd systemd-build
apt-get source "systemd=$version"
sha256sum *.dsc *.tar.* > /out/systemd-source-SHA256SUMS
cd systemd-*
git apply --check /input/kernel/systemd-mount.patch
git apply /input/kernel/systemd-mount.patch
install -m 0644 /input/kernel/systemd-jr-mount.h src/basic/jr-mount-compat.h
dpkg-buildpackage -b -uc -us -j4
cd ..
mkdir /out/systemd-overlay
dpkg-deb -x libsystemd-shared_*_arm64.deb /out/systemd-overlay
sha256sum libsystemd-shared_*_arm64.deb /input/kernel/systemd-mount.patch /input/kernel/systemd-jr-mount.h > /out/systemd-patch-SHA256SUMS
printf '%s\n' "$version" > /out/systemd-version.txt
find /out/systemd-overlay -type f -name '*.so' -exec sha256sum '{}' + > /out/systemd-library-SHA256SUMS
test -s /out/systemd-library-SHA256SUMS
