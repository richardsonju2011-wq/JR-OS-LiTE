#!/bin/sh
set -eu
# Run in an existing authorized stock shell. Reads sysfs/procfs metadata only;
# no sudo, block-device opens, mounts, identifiers, setting or disk writes.
printf 'Stock block-device controller ancestry (not an isolation pass)\n'
for block in /sys/class/block/*; do
    [ -e "$block/partition" ] && continue
    name=${block##*/}
    case "$name" in loop*|ram*|zram*) continue;; esac
    printf '\nblock=%s\n' "$name"
    for field in dev size ro removable; do
        if [ -r "$block/$field" ]; then
            printf '%s=' "$field"
            cat "$block/$field"
        fi
    done
    node=$(readlink -f "$block/device" || :)
    printf 'device_path=%s\n' "$node"
    while [ -n "$node" ] && [ "$node" != /sys ]; do
        case "$node" in /sys/*) ;; *) break;; esac
        if [ -L "$node/driver" ]; then
            printf 'ancestor=%s driver=%s\n' "$node" "$(readlink -f "$node/driver")"
        fi
        if [ -r "$node/of_node/compatible" ]; then
            printf 'compatible='
            tr '\000' ' ' < "$node/of_node/compatible"
            printf '\n'
        fi
        node=${node%/*}
    done
done
printf '\nRoot mount major:minor and options\n'
awk '$5 == "/" {print $3, $6}' /proc/self/mountinfo
