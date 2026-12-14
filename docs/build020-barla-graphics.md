# BARLA graphics candidate — private physical testing only

This candidate reuses the verified original preview kernel and desktop payload, adding Debian firmware-amd-graphics 20250410-2 from the authenticated frozen Debian archive. Package copyright and per-file SHA-256 inventory accompany the VM evidence. No proprietary Apple assets, untrusted repositories or host installations.

Owner confirmed the earlier diagnostic reaches JR_BARLA_TRACE_COMPLETE and stays on physically, with amdgpu loaded but EFI VGA framebuffer. Module presence does not establish driver binding or DRM/KMS success. Missing AMD firmware is a confirmed image gap, not yet an established physical root cause. Wi-Fi/Bluetooth/audio failures are deferred.

Use only the checksum-verified JR-OS-LiTE-x86_64-BARLA-Graphics.iso on the approved external USB. Disconnect other JR live media. First select BARLA graphical startup trace - stays on. Use the existing native login/session selector to select JR Lite (Openbox); no password bypass or autologin has been added. The intended JR interface and applications are unchanged. If black, retest the text diagnostics entry and photograph AMDGPU/DRM messages, bound driver, framebuffer and connector status. Logs are volatile under /run/jr-boottrace.log. A connected connector and amdgpu-bound DRM card are needed to establish native graphics initialization; EFI VGA alone is insufficient.

No nomodeset, driver blacklist, global software-rendering override, forced X11 GDM or authentication change is included. Native Lite already uses X11. Further fallback changes depend on actual graphical evidence.

No internal disk writes, firmware/security changes or installer use during live testing. Android remains off at startup. Keep publication private. QEMU media tests cannot establish physical BARLA graphics success. RC1 remains incomplete, $0 spent.
