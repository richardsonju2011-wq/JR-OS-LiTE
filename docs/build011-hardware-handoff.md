# Build 011 — Hardware Qualification handoff

Starting revision: `e91708670170f1b7db60717207e07c4e6dbd8115`.
All OS components, rootfs inputs and overlays are preserved. This build collects
evidence; no hardware result is assumed and no boot binary is published.

## Round 1: execute and return output

Use only an existing authorized ChromeOS shell. If no shell is available, report
that and stop. Do not enable developer mode, use sudo, install tools, change
security flags, or attach/write boot media for this collection.

If this source file is already available on the Chromebook:

```sh
sh scripts/collect_hardware_qualification.sh
```

Otherwise, open [the exact script](../scripts/collect_hardware_qualification.sh),
review its commands, and paste the contents into the existing shell. It is
self-contained and requires no checkout, download command or installation.
It prints metadata only. Return its complete output including errors; missing
fields remain unknown. It omits hardware serials, HWID, network addresses and
keystrokes. Review other output before sharing.

The collector enumerates every non-partition block entry (except RAM/loop disks)
and walks from its device symlink through each sysfs ancestor. A leaf SCSI `sd`
driver does not establish UFS. We need the actual host driver and DT compatible
binding above it, and whether any ancestor is USB. Do not identify internal
storage from `/dev/sda`, size or removable flag alone.

## Round 2: kernel baseline, after reviewing round 1

Pause after round 1. The next requested command will depend on the readable
config path reported. These are the possible read-only commands, not a request
to execute both now:

```sh
gzip -cd /proc/config.gz
```

or, if only the matching boot config is readable:

```sh
cat "/boot/config-$(uname -r)"
```

They print the full config without writing a target file. If neither is readable,
do not escalate privileges or guess a generic config. Review how to obtain the
exact current-build config through an authorized source instead. Running DTB and
FW_CONFIG provenance may require a later read-only collection; the supplied
0x20003 / 0x42400000 observation remains attributed to the user until confirmed.

## Decisions to make from actual output

| Gate | Evidence and limitation |
| --- | --- |
| Internal controller | Actual sysfs ancestry/driver/DT compatible; still must map the correct physical device |
| Isolation | Compare controller to final DT and early path; stock enumeration alone cannot prove candidate isolation |
| Security | Compare exact stock config and active policy with candidate; source/patch review, key custody, reviewed rebuild and enforcement tests still required |
| Firmware | Current mode, local flags, FWMP restrictions/key hash, applicable firmware overrides and version/key requirements |
| Physical boot | No current pass; only a separately approved qualified trial could provide it |

The reported local `dev_boot_usb=0` is preserved. It does not by itself settle
effective permission: FWMP 0x04 can also enable USB; 0x01 disables developer boot,
0x10 requires official signing, and 0x20 restricts the kernel-key data hash.
`dev_boot_signed_only=0` does not override those restrictions. Unknown applicable
firmware overrides and exact FIT selection remain unresolved. No effective policy
pass is inferred from the public developer-key signature.
[Official FWMP definitions and getter](https://www.chromium.org/chromium-os/fwmp/)

The Build 010 vendor config still fails five JR Debian prerequisites. Diagnostic
collection does not fix that kernel. A passing config comparison would still not
qualify runtime enforcement, source provenance or hardware use.

## Conditional physical USB procedure — not authorized to execute yet

1. Review returned stock diagnostics; establish exact controller, identity and
   effective firmware policy. Stop if policy does not already allow the candidate.
2. Complete a security-qualified kernel/source/key review and reproducible build.
   Preserve the standard keyboard/RT5682S overlays, apply isolation after all
   overlays and inspect the final DT/FIT and early boot code against actual buses.
3. Revalidate FIT, GPT and rootfs. Record exact hashes and all unresolved reviews.
   Generic QEMU startup cannot execute or qualify this MT8189 FIT.
4. Only after all pretrial reviews pass, obtain separate permission for writing
   a specifically identified external USB device. No raw-disk command or physical
   write is authorized by this handoff. Reconfirm the destination is external and
   exclude internal storage before any future write.
5. Only with separate trial authorization and existing compatible policy, use
   the device's documented external-boot flow. Do not alter firmware or settings.
   Keep Android stopped. Record display, input and boot behavior first.
6. Collect external-session metadata immediately. Unexpected internal enumeration
   fails isolation: shut down, stop the trial and investigate offline. Compare
   final DT and early-stage behavior independently; a clean Linux inventory alone
   cannot prove firmware never accessed internal storage.
7. Perform thermal/battery and peripheral checks using the Build 007 runbook.
   Offline-disabled PCIe removes PCI Wi-Fi, so do not label that configuration
   Wi-Fi-qualified. Stop for instability or abnormal heat/power/audio behavior.
8. Use normal shutdown, disconnect external media after power-off, and return to
   normal stock boot without policy changes. If stock boot fails, stop and seek
   device-specific support. Do not Powerwash, reinstall recovery or erase data.

This procedure is unexecuted. Trial permission is not requested while the review
is incomplete. Stable remains prohibited until successful physical validation
and completion of all other release reviews.

## Current pause

Waiting for the user's round-1 live output. Controller identity, effective firmware
acceptance, physical isolation and kernel deployment qualification remain open.
Budget $0. No target actions have been performed by this session.

## User access update

No authorized shell is available, as reported by the user after this handoff. Do not execute the collection or enable developer mode to obtain access. Physical qualification remains paused; existing diagnostic outputs may still be reviewed if provided. No new target evidence has been collected.

Build 011 photo evidence: user photographs show Developer Mode, an alternate-bootloader-not-found error, and entry into the stock external-disk media-wait flow. SHA-256 and provenance are recorded in hardware/build011-photo-evidence.json without republishing images. The external flow is reachable; candidate FIT/key/version acceptance and actual USB boot remain untested. Do not infer effective policy solely from the older local flag or this screen. No changes/actions were performed on the target by this session. Controller, kernel and isolation gates remain pending; do not insert unqualified media into the auto-boot waiting screen.
