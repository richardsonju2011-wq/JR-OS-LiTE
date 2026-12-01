# Build 011 — round-1 findings after reset

The user supplied a structured live diagnostic summary from the recently reset
Chromebook in Guest Mode. `hardware/build011-round1/observations.json` preserves
those values and their provenance. Raw command output and a direct target session
are unavailable. No target settings or disks were changed by this session.

## Diagnostic correction

The earlier collector queried firmware properties through `crossystem`. The user
reported that this indirectly triggered flashrom probing with permission-denied
errors. A read-oriented frontend was not a sufficient guarantee against probing.
Both current collectors now avoid firmware utilities and service queries, including
`crossystem`, `flashrom`, `futility`, `cros_config`, `device_management_client` and
privilege escalation. They use procfs/sysfs metadata plus standard shell readers.
No firmware-value fallback or probe retry is attempted. Missing fields stay unknown.

Do not rerun old collectors or historical inline firmware-query blocks. Build 010's
guide has been corrected and the older handoffs marked superseded. The Linux
regression test places trap executables for the retired tools at the front of PATH
and runs both replacement collectors; any attempted invocation fails the test.
This is a Linux test environment check, not a claim of execution on the Chromebook.

There is no need to repeat round 1 now. In particular, do not attempt sudo, firmware
dumping, recovery tools, mode changes or disk access to recover denied values.

## Confirmed reported internal controller

| Field | User-reported current value |
| --- | --- |
| Device | /dev/sda, 8:0, 125067264 sectors, writable, non-removable |
| Host | /sys/devices/platform/soc/112b0000.ufshci |
| Host driver | ufshcd-mtk |
| DT binding | mediatek,mt8183-ufshci |
| Stock root | 8:3, rw,relatime |

This resolves the previous UFS hypothesis using the reported host ancestry and
binding, rather than guessing from the SCSI disk name. The stock root report is
not an external-root or candidate isolation test. The mt8183-compatible binding
is the driver binding used here; it does not mean the SoC is MT8183.

The Build 010 published compiled-DT isolation report contains exactly:
`/soc/ufshci@112b0000`, `mediatek,mt8183-ufshci`, `status=disabled`.
`scripts/check_storage_mapping.py` compares the reported host/address/driver and
binding to that record and rejects mismatches, missing nodes or enabled status.
The final merged-DT validator now checks the reported UFS compatible string as
well as the existing controller-disabled and keyboard/audio tests.

```sh
python3 -B scripts/check_storage_mapping.py hardware/build011-round1/observations.json hardware/build011-round1/candidate-isolation.json
```

This establishes an offline match for the known internal UFS host. Both MMC hosts
and PCIe are also disabled. It does not prove physical isolation, absence of
alternative enumeration paths, or that firmware/early boot never accesses UFS.
Those reviews and an eventually authorized target test remain required. Preserve
the final isolated DT after all keyboard/audio overlays; PCI Wi-Fi stays disabled
in this conservative candidate. No boot binary is released.

## Kernel security assessment

Reported stock active LSM list: capability, landlock, yama, loadpin, safesetid,
chromiumos, selinux, bpf. An active LSM list is stronger than a config string, but
does not establish the enforcement policy/programs loaded into each subsystem.
[Linux LSM documentation](https://docs.kernel.org/admin-guide/LSM/index.html)

Against the inspected vendor config (SHA-256
`f9e6cb776b5c5963890406539d8ab0816a7abba646ee2938b20f4fb2f3e17f3b`):

- Yama, LoadPin, SafeSetID and ChromiumOS support are explicitly disabled.
- SELinux's build setting is absent/unknown; naming it in CONFIG_LSM does not
  establish compiled support.
- Landlock and BPF LSM support are enabled, but candidate enforcement is untested.
- Stock dmesg_restrict is 1; the candidate config disables the default restriction.
  This is a default/policy gap, not proof of a future runtime sysctl value.
- Stock modules_disabled=0 means there is no global module-loading prohibition.
  It says nothing by itself about signature verification or other loading policy.
- Stock sig_enforce and lockdown are inaccessible, not confirmed disabled.
- The candidate lacks module signature support and the JR AppArmor/Yama/dmesg/
  enforced-signature prerequisites. Stock runtime restrictions cannot be replaced
  merely by writing extra names into a config list.

```sh
python3 -B scripts/qualify_kernel.py candidate.config --observations hardware/build011-round1/observations.json
```

The output remains `deployment_qualified=false`. Current progress is an evidence-
based rejection of this vendor kernel, not a completed deployment qualification.
The new assessment records the observed-stock-LSM gaps and prevents an otherwise
passing config checklist from hiding them.

Remaining work: obtain an authorized exact stock config/build source when available;
review corresponding sources and patches; design documented Debian equivalents
for the observed protections; produce a reviewed kernel/module set with controlled
signing keys and reproducible inputs; verify enforcement and hardware behavior.
Turning on signature flags alone is insufficient without properly signed modules
and a key-management plan. Do not disable current protections to make boot easier.
[Kernel module signing](https://docs.kernel.org/admin-guide/module-signing.html)

## Current firmware evidence supersedes pre-reset assumptions

The user reports normal main firmware, devsw_boot=0, kernkey_vfy=sig, firmware
Google_Obiwan.16378.292.0 and RO firmware Google_Obiwan.16378.100.0. Guest Mode
describes the ChromeOS login session; it is not itself a firmware permission test.
USB and signed-only flags are denied, FWMP is unavailable. The previously supplied
flags and Developer Mode/external-wait photos belong to an earlier state and must
not be applied to the reset device.

Stock kernel signature verification is not acceptance of JR's public developer-key
FIT. No current compatible external boot route is established. Current firmware
policy remains unknown where inaccessible; preserve it, without probing retries.
No physical USB trial is authorized or safe to claim ready from these findings.

## Next boundary

Do not request the same unavailable stock config paths again or rerun firmware
utilities. Existing summary evidence is sufficient for the offline UFS match and
the security rejection. Further source/config or policy evidence must come from
an authorized accessible source. Physical/early-stage isolation and signing-policy
acceptance remain unresolved. Budget $0; no firmware, security or disk changes.
