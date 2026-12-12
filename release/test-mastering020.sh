#!/bin/bash
# Small real GRUB mastering regression, NOT an OS or a boot qualification.
set -euo pipefail
test -f /.dockerenv
export DEBIAN_FRONTEND=noninteractive
snapshot=20261211T000000Z
printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ trixie main\n' "$snapshot" > /tmp/jr-mastering-snapshot.list
options=(-o Dir::Etc::sourcelist=/tmp/jr-mastering-snapshot.list -o Dir::Etc::sourceparts=-)
apt-get "${options[@]}" update
apt-get "${options[@]}" install -y --no-install-recommends grub-pc-bin grub-efi-amd64-bin grub-common xorriso mtools faketime
dpkg-query -W -f='${binary:Package}\t${Version}\n' grub-common xorriso mtools faketime libfaketime
work=$(mktemp -d /tmp/jr-mastering-XXXXXX)
mkdir -p "$work/tree/boot/grub"
printf 'echo JR_MASTERING_FIXTURE_NOT_AN_OS\n' > "$work/tree/boot/grub/grub.cfg"
find "$work/tree" -exec touch -h -d @1796083200 '{}' +
bash /input/release/master-live-iso.sh "$work/tree" "$work/first.iso" f2962e7a-6dc2-5191-81d0-7a2af1c09576
sleep 3
bash /input/release/master-live-iso.sh "$work/tree" "$work/repeat.iso" f2962e7a-6dc2-5191-81d0-7a2af1c09576
cmp "$work/first.iso" "$work/repeat.iso"
sha256sum "$work/first.iso" "$work/repeat.iso"
printf '%s\n' 'JR_GRUB_MASTERING_FIXTURE_REPEAT_PASSED (not an OS boot test)'
