Build 009 preparation reports only. Source-matched keyboard and RT5682S/RT1019P
overlays are compiled and merged before offline storage-controller isolation.
The signed research FIT and GPT candidate are tested as ordinary files.
Generic-kernel QEMU startup does not execute the vendor FIT or target hardware.

No boot binary is released. Vendor kernel security qualification, stock
controller ancestry, physical isolation, exact firmware selection and hardware
functionality remain unresolved. Reported dev_boot_usb=0 blocks current external
developer boot and is preserved. Rootfs and Android startup policy are unchanged.
