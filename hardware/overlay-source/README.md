# Upstream source subset

Unmodified source files retrieved from ChromiumOS kernel revision
`a173fb671d8a9e108e106507a0620ce04cd0648d`. The manifest lists original byte
hashes; license and copyright notices remain in each source file.

Source URL pattern:
`https://chromium.googlesource.com/chromiumos/third_party/kernel/+/REVISION/PATH`

`include/dt-bindings/input/linux-event-codes.h` records the upstream symlink
target as text so Windows checkouts need no symlink privileges. The build
materializes the pinned target into a temporary directory. Sources are
preprocessed and compiled there; committed originals remain unchanged.

Overlay sources have GPL-2.0-or-MIT terms; some headers are GPL-2.0, including
the input UAPI header's Linux-syscall-note exception. See the accompanying
upstream license texts. No vendor kernel binary is redistributed here.
