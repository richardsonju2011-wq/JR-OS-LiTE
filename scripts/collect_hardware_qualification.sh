#!/bin/sh
# Stock ChromeOS metadata only. No sudo, device opens, mounts or target writes.
# Continue on unavailable fields so missing evidence is visible.
printf 'JR Build 011 diagnostic round 1\n'
uname -r
for field in model compatible; do
    file=/proc/device-tree/$field
    if [ -r "$file" ]; then
        printf '%s=' "$field"; tr '\000' ' ' < "$file"; printf '\n'
    else
        printf '%s=unavailable\n' "$field"
    fi
done
printf 'Firmware mode/flags, FWMP and SKU are not queried by this metadata collector.\n'
for block in /sys/class/block/*; do
    [ -e "$block" ] || continue
    [ -e "$block/partition" ] && continue
    case "${block##*/}" in loop*|ram*|zram*) continue;; esac
    printf '\nblock=%s\n' "${block##*/}"
    for field in dev size ro removable; do
        if [ -r "$block/$field" ]; then printf '%s=' "$field"; cat "$block/$field"; fi
    done
    node=$(readlink -f "$block/device" 2>/dev/null)
    printf 'device_path=%s\n' "$node"
    while [ -n "$node" ] && [ "$node" != /sys ]; do
        case "$node" in /sys/*) ;; *) break;; esac
        if [ -L "$node/driver" ]; then
            printf 'ancestor=%s driver=%s\n' "$node" "$(readlink -f "$node/driver")"
        fi
        if [ -r "$node/of_node/compatible" ]; then
            printf 'compatible='; tr '\000' ' ' < "$node/of_node/compatible"; printf '\n'
        fi
        node=${node%/*}
    done
done
awk '$5 == "/" {print "root_major_minor=" $3, "options=" $6}' /proc/self/mountinfo
for file in /sys/kernel/security/lsm /proc/sys/kernel/dmesg_restrict /proc/sys/kernel/modules_disabled /sys/module/module/parameters/sig_enforce /sys/kernel/security/lockdown; do
    if [ -r "$file" ]; then
        printf '%s=' "$file"; cat "$file"
    else
        printf '%s=unavailable\n' "$file"
    fi
done
if [ -r /proc/config.gz ]; then
    printf 'Stock config available: /proc/config.gz (collect in round 2)\n'
elif [ -r "/boot/config-$(uname -r)" ]; then
    printf 'Stock config available: /boot/config-%s (collect in round 2)\n' "$(uname -r)"
else
    printf 'Stock config unavailable at standard readable paths\n'
fi
printf 'End round 1. No hardware or boot qualification is implied.\n'
