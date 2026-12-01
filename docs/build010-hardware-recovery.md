# Build 010 — v1.0 RC1 preparation

Continue from `67fa0e2f7549db0d082bc4b74b50fcf1ce445e46`. RC1 is a source and
preparation milestone. v1.0 Stable requires successful physical validation.
No firmware, security setting, internal storage or physical disk changes are
authorized. No qualified boot binary currently exists.

## Exact read-only stock diagnostics

Run only in an already available, authorized ChromeOS shell. If that shell is
unavailable, stop; do not enable developer mode or weaken policies to obtain it.
The commands below read metadata and print results. They do not open /dev/sda,
mount anything, install software, or write output files on the Chromebook.

With an existing source copy, run:

```sh
sh scripts/collect_storage.sh
sh scripts/collect_boot_policy.sh
```

Without a source copy, paste this exact controller-ancestry query:

```sh
printf 'Reported internal candidate: sda\n'
for f in dev size ro removable; do
    if [ -r "/sys/class/block/sda/$f" ]; then
        printf '%s=' "$f"
        cat "/sys/class/block/sda/$f"
    fi
done
node=$(readlink -f /sys/class/block/sda/device)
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
awk '$5 == "/" {print "root_major_minor=" $3, "options=" $6}' /proc/self/mountinfo
```

If sda is absent, report that; do not substitute a guessed device. Use the full
collector to enumerate other disks. The leaf driver may be sd; identify the UFS,
MMC or other host driver higher in the actual chain. Names, capacity, partition
count and removable flags alone cannot identify internal storage. UFS at
112b0000 remains a hypothesis until live ancestry matches it.

Read the available baseline without privilege escalation:

```sh
uname -r
for field in model compatible; do
    if [ -r "/proc/device-tree/$field" ]; then
        printf '%s=' "$field"
        tr '\000' ' ' < "/proc/device-tree/$field"
        printf '\n'
    fi
done
if [ -r /proc/config.gz ]; then
    gzip -cd /proc/config.gz
elif [ -r "/boot/config-$(uname -r)" ]; then
    cat "/boot/config-$(uname -r)"
else
    printf 'Stock kernel config unavailable\n'
fi
for file in /sys/kernel/security/lsm /proc/sys/kernel/dmesg_restrict /proc/sys/kernel/modules_disabled /sys/module/module/parameters/sig_enforce; do
    if [ -r "$file" ]; then printf '%s=' "$file"; cat "$file"; fi
done
for property in fwid devsw_boot dev_boot_usb dev_boot_signed_only kernkey_vfy; do
    printf '%s=' "$property"
    crossystem "$property"
    printf '\n'
done
```

Unavailable or permission-denied evidence remains unknown. Do not use sudo or
change settings for this collection. Review output for personal information
before sharing. The inline commands omit serial numbers and HWID; the older
full policy collector includes HWID, which can be redacted before sharing.

## Kernel and isolation qualification

Run on the development machine with actual supplied config files:

```sh
python3 -B scripts/qualify_kernel.py candidate.config --baseline stock.config
python3 -B scripts/check_readiness.py hardware/build010-readiness.json
```

Exit 2 means unresolved or failed prerequisites. The JR Debian policy requires
module signature support/enforcement, AppArmor, Yama, dmesg restriction and the
listed memory protections. The candidate lacks five required settings; the
stock baseline is missing. Comparing known review settings is not a complete
config/policy audit. Reconcile ChromeOS-specific protections with the Debian
design; do not discard them silently. A reviewed source/patch set, reproducible
kernel rebuild, key custody plan and actual enforcement tests are still needed.
Public developer-key FIT consistency alone is not a trust or firmware-policy pass.

Offline DT validation disables MMC 11230000/11240000, UFS 112b0000 and PCIe
112f0000 after the keyboard/audio overlays. This also disables PCI Wi-Fi.
Inspect the final DT and early path against observed controller ancestry. A
USB-root argument or writable external root does not hide internal drives.

If a separately authorized external trial later becomes possible, collect
`python3 -B scripts/hardware_report.py` using existing Python. Assess the saved
report on the development machine with
`python3 -B scripts/assess_isolation.py inventory.json`. Unknown root ancestry,
empty evidence or any non-USB block device fails the metadata check. Even a
metadata pass does not qualify firmware/earlier boot or prove physical isolation.
Do not proceed with a trial while dev_boot_usb=0 or any release review is pending.

## Hardware trial and recovery plan

Before any future separately authorized trial, complete the Build 007 runbook:
identity and firmware policy, security-qualified kernel, final DT/FIT selection,
early storage isolation, source/license review, signed-artifact hashes and a
reviewed recovery path. Record observer, image/config hashes and each result.
No raw-disk writing commands are provided under current permissions.

1. Verify display and input first; stop if the session is unstable.
2. Immediately inspect block enumeration and root ancestry. An unexpected
   internal device is an isolation failure: shut down and investigate offline.
3. Check battery/thermal readings against stock behavior. Stop for abnormal heat,
   power behavior, kernel errors or unsafe audio behavior. Preserve all controls.
4. Test audio at low volume only after codec qualification. Test GPU, Wi-Fi,
   Bluetooth, touchpad, lid and suspend separately; enumeration alone is no pass.
5. Keep Android stopped for the initial desktop tests. Guest launch needs its
   own KVM, display, memory-reserve and storage-isolation qualification.

To leave an unstable external session, use normal shutdown if responsive. After
power-off, disconnect external media and use the normal stock boot path without
changing flags, firmware or developer-mode state. If stock boot does not return,
stop and seek device-specific support. Do not initiate recovery reinstallation,
Powerwash or repair commands that erase internal data. This recovery plan has
not been exercised on the target and does not establish trial readiness.

## Desktop, installer and Android scope

The native Tk desktop provides session first steps, system information and an
explicit requirements check. It launches no Android process at startup. The
graphical installer reviews paths/checksum and copies only to a new ordinary
image file; it is not an internal-disk installer or USB writer. No unavailable
physical installation is implied by its interface.

KVM/Binder config flags are present in the vendor config but runtime and Mali
graphics are unverified. The requirements panel reports metadata only. Existing
controller tests use a simulated crosvm endpoint; they do not prove Android boot.
Waydroid needs a Wayland session; the preserved desktop uses Openbox/Xorg. No
Android packages or background service have been enabled.
[crosvm requirements](https://crosvm.dev/book/running_crosvm/requirements.html) /
[Waydroid requirements](https://docs.waydro.id/usage/install-on-desktops)

## Verified RC1 preparation results

Source `79114b28dcfc9b983864a31af71cee9524b33237` passed x86-64/ARM64 native component tests, repeated ARM64 rootfs comparison and graphical desktop boot, final DT/FIT/GPT checks and generic-kernel disk startup. [Published reports](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/tag/build-010-rc1) contain 12 report/checksum files with no boot binary. Downloaded evidence and exact run provenance are in hardware/build010-evidence. No service-start failures were reported in the final generic disk test; full service health is not qualified.

The vendor kernel fails five JR prerequisites and lacks a stock baseline. No target diagnostics were collected during this build. Firmware acceptance, storage-controller identification, physical isolation and peripherals remain unverified. v1.0 Stable is not designated.
