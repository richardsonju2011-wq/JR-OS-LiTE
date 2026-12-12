#!/bin/bash
# Build-time clock control only; no host clock or runtime OS changes.
set -euo pipefail
test -f /.dockerenv
test "$#" -eq 3
tree=$1; output=$2; guid=$3
test -d "$tree"
test ! -e "$output"
[[ "$guid" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]]
epoch=1796083200
stamp=$(date -u -d "@$epoch" +%Y%m%d%H%M%S00)
clock=$(date -u -d "@$epoch" '+%Y-%m-%d %H:%M:%S')
# GRUB's embedded search UUID and its generated files must agree with the
# volume date. Merely overriding xorriso's date leaves GRUB's own clock free.
# Only this construction process and its children see the fixed wall clock;
# monotonic time remains real. No faketime library enters the live rootfs.
TZ=UTC SOURCE_DATE_EPOCH=$epoch FAKETIME_DONT_FAKE_MONOTONIC=1 \
    faketime -f "$clock" grub-mkrescue -o "$output" "$tree" -- \
    -volid JR_LITE_020 -volume_date uuid "$stamp" \
    -volume_date all_file_dates "$stamp" -boot_image any "gpt_disk_guid=$guid"
