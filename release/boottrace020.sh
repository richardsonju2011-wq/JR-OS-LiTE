#!/bin/sh
# Observer only: no mounting, device writes, service changes or power actions.
set -u
case " $(cat /proc/cmdline) " in *" jr.boottrace "*) ;; *) exit 0 ;; esac
exec >> /run/jr-boottrace.log 2>&1
emit() { printf '%s\n' "$*" > /dev/console; printf '%s\n' "$*"; }
emit 'JR_BARLA_STAGE systemd-observer-started'
dmesg 2>/dev/null | grep 'JR_BARLA_STAGE' | tail -n 12 | while IFS= read -r line; do emit "$line"; done
count=0
for pause in 0 10 20 30 30 30; do
    sleep "$pause"
    emit "JR_BARLA_SNAPSHOT $count (read-only; no automatic shutdown)"
    # Copy only bounded status output to the screen and volatile /run log.
    {
        timeout 5 systemctl list-jobs --no-pager --no-legend
        for unit in sysinit.target basic.target multi-user.target graphical.target gdm.service plymouth-quit-wait.service jr-live-splash-handoff.service; do
            printf '%s: ' "$unit"
            timeout 5 systemctl is-active "$unit" || true
        done
        printf 'Mounted paths and filesystem types:\n'
        printf 'JR_BARLA_ROOT_FSTYPE '; findmnt -n -o FSTYPE /
        printf 'JR_BARLA_SWAP_COUNT '; swapon --noheadings --show=NAME | wc -l
        findmnt -rn -o SOURCE,TARGET,FSTYPE | head -n 22
        printf 'Relevant loaded drivers:\n'
        grep -E '^(usb_storage|uas|xhci|ehci|mmc|sdhci|amdgpu|cros_ec|i8042|atkbd|snd|sof)' /proc/modules || true
        printf 'Framebuffer:\n'
        for node in /sys/class/graphics/fb*/name; do [ ! -f "$node" ] || cat "$node"; done
        printf 'DRM devices, bound drivers and connector status:\n'
        for node in /sys/class/drm/card[0-9]; do
            [ ! -e "$node" ] || { printf '%s driver=' "$node"; readlink -f "$node/device/driver"; cat "$node/device/vendor" "$node/device/device" 2>/dev/null; }
        done
        for node in /sys/class/drm/card*-*/status; do [ ! -f "$node" ] || { printf '%s ' "$node"; cat "$node"; }; done
        printf 'Display/login processes (no arguments or input contents):\n'
        ps -eo pid,stat,comm | grep -E 'gdm|gnome|Xorg|Xwayland|plymouth' || true
        printf 'Recent kernel display/audio/firmware/probe messages:\n'
        dmesg 2>/dev/null | grep -Ei 'amdgpu|drm|fbcon|firmware.*(fail|error)|drm.*(fail|error)|(snd|sof|acp|audio|probe).*(error|fail|defer)' | tail -n 20 || true
        printf 'Recent display-manager status:\n'
        timeout 5 journalctl -b -u gdm -u jr-live-splash-handoff --no-pager -o cat -n 8 || true
    } > /run/jr-boottrace-snapshot.txt 2>&1
    cat /run/jr-boottrace-snapshot.txt >> /run/jr-boottrace.log
    cat /run/jr-boottrace-snapshot.txt > /dev/console
    count=$((count+1))
done
emit 'JR_BARLA_TRACE_COMPLETE system remains powered on; photograph results'
