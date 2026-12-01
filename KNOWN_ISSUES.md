# Known issues

| Issue | Evidence and remaining requirement |
| --- | --- |
| ChromiumOS build host | The ThinkPad measured about 7.76 GiB RAM and 27.42 GiB free initially, with zero WSL distributions. Standard hosted CI can run components. A full build needs access to an authorized x86-64 Linux builder with SDK chroot and mount privileges, 32 GB RAM and 200 GB free at build time. |
| Public base image | Public archive search found no Skywalker or Obiwan image, and anonymous access could not list the prebuilt package bucket. Resolve the inherited binhosts and full dependency closure inside a matching Skywalker sysroot. Image contents, actual signing and kernel/FIT remain untested. Mali redistributability requires review. |
| Rev 3 external boot | The handoff reports enabled USB boot permission. The exact SKU, firmware signing policy and internal-storage isolation remain open. Physical boot and all target hardware tests are pending. |
| Desktop and installer | Native Portage jobs built and verified the JR package payload on ARM64 and x86-64. The ChromiumOS integration still needs Skywalker dependency resolution and an Exo/Sommelier/Xwayland login test. The image session limits the installer to temporary files. |
| Android | ARM64 artifact and profile checks are tested. The guest artifacts, actual boot, KVM on the Chromebook, and guest display and graphics acceleration remain unverified. |
