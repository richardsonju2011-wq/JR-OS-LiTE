# Known issues

| Issue | Evidence and remaining requirement |
| --- | --- |
| ChromiumOS build host | The ThinkPad measured about 7.76 GiB RAM and 27.42 GiB free initially, with zero WSL distributions. Standard hosted CI can run components. A full build needs access to an authorized x86-64 Linux builder with SDK chroot and mount privileges, 32 GB RAM and 200 GB free at build time. |
| Public base image | Public archive search found no Skywalker or Obiwan image. Google's matching stock recovery family is for restoring ChromeOS. The complete Skywalker dependency closure, build, package inventory, actual signing and kernel/FIT remain untested. Mali redistributability requires review. |
| Rev 3 external boot | The handoff reports enabled USB boot permission. The exact SKU, firmware signing policy and internal-storage isolation remain open. Physical boot and all target hardware tests are pending. |
| Desktop and installer | A native user-space desktop and image-file installer work on the ThinkPad. The new ChromiumOS integration still needs package resolution and an Exo/Sommelier/Xwayland session test. The image session limits the installer to short-lived temporary files. |
| Android | ARM64 artifact and profile checks are tested. The guest artifacts, actual boot, KVM on the Chromebook, and guest display and graphics acceleration remain unverified. |
