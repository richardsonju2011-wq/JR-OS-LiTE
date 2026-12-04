#!/bin/bash
# Disposable CI build only; no host installation or production rootfs change.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive LC_ALL=C SOURCE_DATE_EPOCH=1796083200
export DEB_BUILD_OPTIONS='nocheck nodoc' DEB_BUILD_PROFILES='nocheck nodoc noudeb'
test -d /out && test -w /out
version=2.56.2-1+deb13u2
stamp=20261130T000000Z
rm /etc/apt/sources.list.d/debian.sources
for suite in trixie trixie-updates; do
    printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ %s main\n' "$stamp" "$suite"
    printf 'deb-src [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ %s main\n' "$stamp" "$suite"
done > /etc/apt/sources.list
apt-get -o Acquire::Retries=2 update
apt-get install -y --no-install-recommends build-essential dpkg-dev git ca-certificates python3-gi xvfb xauth "at-spi2-core=$version"
apt-get build-dep -y --no-install-recommends --build-profiles=nocheck,nodoc,noudeb "at-spi2-core=$version"
cd /out
mkdir atspi-build
cd atspi-build
apt-get source "at-spi2-core=$version"
sha256sum *.dsc *.tar.* > /out/atspi-source-SHA256SUMS
# A second exact pin supplements apt's signed source-index verification.
printf '%s  %s\n' fdc29076f15571f77ca8cad9b8a342d620f4886488db32fa3da4a590ad60628e "at-spi2-core_${version}.dsc" | sha256sum -c -
cd at-spi2-core-*
git apply --check /input/debian/atspi-session-registration.patch
git apply /input/debian/atspi-session-registration.patch
# Build only architecture packages with Debian's actual hardening rules.
dpkg-buildpackage -B -uc -us -j2
cd ..
mkdir /out/atspi-overlay
arch=$(dpkg --print-architecture)
dpkg-deb -x "at-spi2-core_${version}_${arch}.deb" /out/atspi-overlay
printf '%s\n' "$version" > /out/atspi-version.txt
sha256sum "at-spi2-core_${version}_${arch}.deb" /input/debian/atspi-session-registration.patch /out/atspi-overlay/usr/libexec/at-spi2-registryd > /out/atspi-patch-SHA256SUMS
# Reproduce the lost-registration-reply bug with the real stock daemon, then
# require the patched daemon's real QueryEndSession response on a private bus.
xvfb-run -a dbus-run-session -- python3 -B /input/debian/test-atspi-registration.py /usr/libexec/at-spi2-registryd timeout
xvfb-run -a dbus-run-session -- python3 -B /input/debian/test-atspi-registration.py /out/atspi-overlay/usr/libexec/at-spi2-registryd response
