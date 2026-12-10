# Build 020 actual interface captures

[Actual ARM64 Firefox window, 1920×1080](../hardware/build020-evidence/9e218c4-48621868883/browser-cache-arm64/frames/boot-203.png), from the first complete ARM browser trial pass. Normal-user launch, no sandbox-disable flags; this is a QEMU development-image trial, not target-hardware or deployed combined-payload qualification.

[Download the current screenshot-only ZIP](screenshots/build020-dec10-verified.zip) · [SHA-256](screenshots/build020-dec10-verified.zip.sha256). Four unchanged PNGs, per-image provenance and scope; no boot images.

Current successful qualification captures, unmodified original PNGs:

* [Actual ARM64 GNOME desktop, 1920×1080](../hardware/build020-evidence/f6873c7-48559294430/actual-gnome-arm64/boot-360.png), from the passing four-way session/screen-lock run 48559294430. This is a QEMU desktop, not physical hardware evidence.
* [Actual installed Firefox ESR details, 1280×800](../hardware/build020-evidence/f6873c7-48559294528/browser-firefox-amd64/frames/boot-120.png), from the complete passing x86 canonical-ID overlay trial. The same run launched and removed Firefox; ARM failed separately. Production browser source is not yet changed. Upstream missing preview images remain visible as drawn.


[Actual ARM64 notification-binding trial, 1920×1080](../hardware/build020-evidence/2ab50ef-48542142107/shell-context-arm64/ctypes-1920x1080/notifications.png): native Linux/Xvfb component test with real D-Bus delivery, not a full OS boot or adopted candidate. Baseline/trial source hashes, RAM reports and library maps are preserved on both architectures.

Latest actual integrated-image originals (`8e3f303`, job 145476424324), 1920×1080, unaltered PNG bytes verified against artifact provenance:

- [Native installer GPT/SHA-256 progress with speed/ETA](../hardware/build020-evidence/8e3f303-47458059009/current-payload-installer-reports/current-installer-frames/installer-live/boot-199.png). This is integrity checking, not a screenshot of copying.
- [Native JR desktop booted from the actual installed virtual disk](../hardware/build020-evidence/8e3f303-47458059009/current-payload-installer-reports/current-installer-frames/installer-copied/boot-011.png).

Additional current 1920×1080 actual QEMU captures:

- [Genuine GNOME / Yaru desktop](../hardware/build020-evidence/8e3f303-47457888571/actual-gnome-arm64/boot-040.png).
- [Native App Center removal authorization](../hardware/build020-evidence/8e3f303-47457888615/app-center-arm64/boot-200.png). Upstream unavailable catalog preview placeholders remain visible; no pixels are repaired.

[Current x86 GNOME authenticated lock screen, 1280×800](../hardware/build020-evidence/00e9acd-47492645279/actual-gnome-amd64/boot-154.png). The actual run passed Escape/wrong-password rejection and correct-password unlock; its default virtual display differs from the 1920×1080 candidate installer and ARM captures.

[Actual repeated ARM GNOME lock failure, 1920×1080](../hardware/build020-evidence/00e9acd-47492645279/actual-gnome-arm64/boot-327.png). GNOME reports a blocked keyboard grab after four real transitions. This is failure evidence, not a successful lock or completed test.

The source label is a deterministic installed-component fingerprint, not a Git commit. Display-inactive captures are retained as diagnostics and are not presented as successful UI captures. Previous genuine captures remain preserved.

RC1 is incomplete. These are original PNGs from executed Linux interfaces, not
mockups. Each evidence directory includes provenance and file hashes. A visible
screen proves that screen was drawn; it does not qualify every operation in its
workflow. Existing captures are retained.

| Capture | Environment and qualification scope |
| --- | --- |
| [JR Desktop / GNOME](../hardware/build020-evidence/2ab70fa-47258739135/current-payload-candidate-kernel-frames/current-gnome-frames/boot-080.png) | 1920×1080, ARM64 QEMU, actual unchanged candidate kernel and complete rootfs; desktop/security boot passed at 2ab70fa. Not Chromebook firmware boot. |
| [JR Lite](../hardware/build020-evidence/2ab70fa-47258739135/current-payload-candidate-kernel-frames/current-lite-frames/boot-029.png) | 1920×1080, ARM64 QEMU, same candidate-kernel qualification. |
| [JR setup review and native authorization](../hardware/build020-evidence/e8ebdb3-47321828521/app-center-amd64/boot-040.png) | 1280×800, x86-64 QEMU; existing-account setup passed. This does not qualify first-account creation. |
| [App Center preparing a real installation](../hardware/build020-evidence/00c6f65-47326979372/app-center-amd64/boot-140.png) | 1280×800, x86-64 QEMU. PackageKit later reported a successful Calculator install and its window launched; removal failed, so the complete store workflow remains unqualified. Missing upstream application preview images returned HTTP 404. |
| [Authenticated GNOME lock screen](../hardware/build020-evidence/c155aed-47328847051/actual-gnome-amd64/boot-300.png) | 1280×800, x86-64 QEMU. Four real authenticated desktop transitions passed; Escape/wrong password denied, correct password accepted. This pass does not waive ARM64 reliability failures. |
| [Desktop booted from the actual installed disk](../hardware/build020-evidence/00c6f65-47326980259/current-payload-installer-reports/current-installer-frames/installer-copied/boot-012.png) | 1280×800, ARM64 QEMU and unchanged candidate kernel. Actual 2,485,125,120-byte graphical copy, cancellation/retry, SHA-256, copied-disk boot/reboot/security/fsck passed. Full reports retain the separate Plymouth failure and inactive-display capture gap. |
| [First-account JR desktop choice](../hardware/build020-evidence/81bedd0-47332636835/first-account-amd64/boot-092.png) | 1280×800, x86-64 QEMU. Real native account/password provisioning and JR setup completed; filesystem/on-disk completion checks passed. The new reboot/persistence extension is separately pending. |
| [Actual installed-application removal confirmation](../hardware/build020-evidence/52e7a50-47332340052/app-center-amd64/boot-160.png) | 1280×800, x86-64 QEMU. Full password-authorized install/launch/remove, manual metadata refresh, protected-package checks, zero stopped store processes, native PackageKit idle exit and fsck passed. ARM store remains unqualified. |

[Earlier native Lite component captures](../hardware/build020-evidence/requalification-6075dcb)
include 1366×768 and 1920×1080 Linux/Xvfb windows on both architectures. Those
are component tests, distinct from complete operating-system boots.

New first-account, login/lock, installer, and store completion captures are added
only when the corresponding actual run supplies evidence. Pending jobs and
failure screens are never relabeled as successful qualification. No physical
boot binary or target-hardware compatibility is established by these captures.

| [Actual ARM64 authenticated login after a real reboot](../hardware/build020-evidence/49b84c7-47387112217/first-account-arm64/boot-300.png) | 1920x1080, ARM64 QEMU. Actual native account/JR setup, changed boot ID, wrong-password PAM rejection, correct GDM login, preserved preferences/files, exclusive remembered Lite, clean shutdown/fsck passed. This is a disposable test account, not a target-hardware capture. |

| [Candidate-kernel GNOME after the verified terminal fix](../hardware/build020-evidence/987131e-47394115705/current-payload-candidate-kernel-frames/current-gnome-frames/boot-040.png) | 1920x1080, actual ARM64 candidate kernel, updated userspace systemd library and real GNOME. New PTY and prior negative security controls pass; no early visible splash or physical compatibility pass. The offline fixture clock is not a wall-clock qualification. |

| [Native removal authentication after lock recovery](../hardware/build020-evidence/2fd9ebf-47394729138/app-center-amd64/boot-160.png) | 1280x800 x86-64 QEMU, original passing native install/launch/remove run. Real lock rejected wrong password and accepted correct password before removal; no lock or authorization policy disabled. ARM store reliability remains open. |

| [Real ARM64 GNOME authenticated lock after switching](../hardware/build020-evidence/696eb5e-47395975668/experimental-atspi-gnome-arm64/frames/boot-180.png) | 1920x1080, matching userspace-daemon experiment. Four authenticated transitions and Escape/wrong-password rejection/correct unlock passed; production builder integration is a separate pending qualification. |

| [Visible actual full-size installer integrity check](../hardware/build020-evidence/f91b46a-47397116688/current-payload-installer-reports/current-installer-frames/installer-live/boot-198.png) | 1280x800 ARM64 candidate-kernel QEMU. Actual 2.49 GB installation/cancellation/retry, native lock recovery, SHA verification, copied-disk boot/reboot/security/fsck passed. Predates the accessibility/Cairo rootfs integration. |

## Integrated native account qualification at 977ee7a

[Actual ARM64 password setup, 1920×1080](../hardware/build020-evidence/977ee7a-47442956808/first-account-arm64/boot-080.png). Both ARM64 and x86 native account/setup/reboot/password/persistence jobs passed in run 47442956808; original images and logs are retained for both. This is a real upstream native screen with the deployed Cairo renderer, not a mockup. Optional autologin/browser variants remain separate acceptance gates.

[ARM64 App Center preparing its actual Calculator installation, 1920×1080](../hardware/build020-evidence/977ee7a-47442957220/app-center-arm64/boot-160.png). The same actual run completed password-authorized installation, application launch, native negative/positive lock checks and removal; the PNG itself depicts preparation, not completion. Missing upstream application preview images are preserved as drawn. Both architecture original store captures are retained beside it.

[ARM64 App Center showing the installed Calculator with Open/removal controls, 1920×1080](../hardware/build020-evidence/977ee7a-47442957220/app-center-arm64/boot-200.png). Original capture from the completed native transaction workflow; upstream missing preview-image placeholders are preserved.

[Actual candidate-kernel Try/Install screen, 1920×1080](../hardware/build020-evidence/977ee7a-47443004461/current-payload-installer-reports/current-installer-frames/installer-live/boot-181.png). The original image visibly shows the real screen after native password unlock. This run later failed because the capture helper destroyed its Tk window with XDestroyWindow; copying was not reached. The image is not installer completion evidence.

Native normal-close regression captures at [1366×768 ARM64](../hardware/build020-evidence/baa04cb-47449783010/desktop-arm64/1366x768/desktop-after-try-install-close.png) and [1920×1080 x86](../hardware/build020-evidence/baa04cb-47449783010/desktop-x86_64/1920x1080/desktop-after-try-install-close.png) show the real desktop after normal popup closing. Both architectures passed at both resolutions. These are native Xvfb/Openbox component captures, distinct from full QEMU OS boots.

## Successful full-size installation at baa04cb

[Actual 1920×1080 installer integrity progress](../hardware/build020-evidence/baa04cb-47450059629/current-payload-installer-reports/current-installer-frames/installer-live/boot-156.png), [real Try/Install window](../hardware/build020-evidence/baa04cb-47450059629/current-payload-installer-reports/current-installer-frames/installer-live/boot-146.png), and [native desktop booted from the actual copied disk](../hardware/build020-evidence/baa04cb-47450059629/current-payload-installer-reports/current-installer-frames/installer-copied/boot-018.png). The same actual candidate-kernel run passed 2,485,125,120-byte GUI cancellation/retry/copy, SHA-256, live/copied reboots, native security replay and read-only fsck. The progress PNG depicts checking GPT/SHA-256, not the copy phase. This predates the final setup deadline and agent optimization; physical firmware/boot compatibility remains unqualified. Original clocks and pixels are retained unchanged.

Actual restored-archive ARM64 QEMU Lite desktop at 1920×1080: `hardware/build020-evidence/29a4f0d-48547436201/actual-arm64-boot-frames/jr-boot-evidence/boot-051.png`. Strict repeated archive/manifest comparison and guest shutdown passed; generic kernel, not physical Chromebook qualification. Earlier black frames are retained and are not presented as a visible splash.

Refreshed native ARM64 account provisioning at 1920×1080: `hardware/build020-evidence/29a4f0d-48547436016/first-account-arm64/boot-080.png` shows the real upstream keyboard-layout page. Full native account creation, JR preferences, actual reboot, wrong-password denial/correct login and persistence/fsck passed on both architectures. This is not a new wizard design or hardware qualification.

Passing targeted ARM64 GNOME native lock at 1920×1080: `hardware/build020-evidence/b778f8e-48553259251/gnome-grab-diagnostic-arm64/frames/boot-320.png`; original Escape/wrong/correct-password assertions passed. Actual x86 Firefox window at 1280×800: `hardware/build020-evidence/416d383-48554295759/browser-firefox-amd64/frames/boot-126.png`. Firefox installation/default preferences/launch passed, but this overall run failed removal; it is not complete browser qualification and does not satisfy the requested higher resolutions. Original failed ARM loading-page captures are retained too.
