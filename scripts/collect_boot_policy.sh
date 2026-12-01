#!/bin/sh
# Metadata-only replacement. No firmware utilities, service queries or escalation.
printf 'Kernel policy metadata; firmware acceptance cannot be determined here.\n'
uname -r
for file in /sys/kernel/security/lsm /proc/sys/kernel/dmesg_restrict /proc/sys/kernel/modules_disabled /sys/module/module/parameters/sig_enforce /sys/kernel/security/lockdown; do
    if [ -r "$file" ]; then
        printf '%s=' "$file"; cat "$file"
    else
        printf '%s=unavailable\n' "$file"
    fi
done
printf 'Firmware flags, mode, signing keys and FWMP remain uncollected.\n'
