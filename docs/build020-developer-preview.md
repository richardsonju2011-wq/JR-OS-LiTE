# JR OS Lite x86-64 Developer Preview

Experimental **live-testing-only prerelease**, not RC1 or Stable. No physical
BARLA compatibility is claimed. The intended tester has an AMD BARLA Chromebook
with existing MrChromebox UEFI; its firmware must remain unchanged.

The preview uses frozen source `176372a`, not unfinished later Wayland changes.
Expected ISO SHA-256:
`9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996`.
The downloadable name is `JR-OS-LiTE-x86_64-Developer-Preview.iso`.

Evidence: exact image repeat and BIOS/UEFI CD/virtual USB boots passed
[49111285029](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49111285029).
That exact frozen image also passed actual native EFI installation, two native
password-authenticated Lite boots and final ext4/FAT32 checks in
[49121762276](https://github.com/richardsonju2011-wq/JR-OS-LiTE/actions/runs/49121762276).
These are VM results. They do not qualify physical installation.

## Live testing

1. Download the ISO and SHA256SUMS from the same prerelease. In PowerShell use
   `Get-FileHash .\JR-OS-LiTE-x86_64-Developer-Preview.iso -Algorithm SHA256`.
   Compare the full digest before using the file.
2. Writing a USB erases its contents. Obtain explicit approval for the exact
   disposable external USB destination before flashing; never select internal
   Chromebook storage. No physical flashing is performed by this project job.
3. Use the existing firmware's boot picker for the external USB. Choose
   **Try JR OS Lite**. Do not use installation or recovery commands.
4. Follow the native account provisioning screen and select JR Lite. The live
   root is a RAM overlay: accounts, passwords, files and preferences created
   there are temporary. Do not assume they survive shutdown.
5. Do not open/mount internal storage in a file manager, launch disk tools or
   select Install. Test display, keyboard, touchpad, network, sound and shutdown.
   Report observed behavior rather than assuming support from a boot menu.
6. Shut down normally, remove the USB after power-off and boot the existing OS.
   If firmware rejects the image, stop and report its exact message. Do not
   change firmware, Secure Boot policy or device-management settings.

## Known limits

- Secure Boot is **not qualified** for this image. The signed reconstruction
  prototype currently fails GPT/El Torito assembly. A firmware rejection is a
  test blocker, not permission to disable protections.
- GNOME Wayland repeated logout/login is unresolved on both VM architectures:
  GDM visibly returns, but accessibility registry activation stalls. Prefer the
  already-qualified Lite path; retain accessibility and native password login.
- First-account behavior on this physical BARLA is unverified. GDM starting in
  a VM does not prove the full physical onboarding/desktop path.
- Live automount/swap/persistence discovery is restricted and maintenance jobs
  are guarded. These VM checks are not proof of isolation on untested hardware.
  Do not write or mount internal disks during this preview.
- The graphical installer remains in the exact frozen image but is outside
  this live-only physical test scope. Do not install it on BARLA/internal storage.
- Android remains off at startup. Preserve existing x86 on-demand controls;
  nested virtualization, graphics and Android on BARLA are unverified. ARM64
  Android/crosvm/KVM/Mali remain unresolved.
- Manual upgrades, production security-update policy, extended stability,
  installed/default Wayland and final RC1 identity gates remain incomplete.
  This frozen snapshot is for isolated testing, not daily or sensitive use.

The prerelease includes package identities, copyright notices, corresponding
Debian source archives (including Built-Using sources), JR source/build scripts,
audit reports and SHA-256 checksums. Upstream licenses remain applicable; no
proprietary Apple or Google runtime assets are added. A draft without completed
audits is not a public release and has no promised download URL.
