#!/bin/bash
# Invoked only after this same build's real runtime qualification succeeds.
set -euo pipefail
bash /tools/release/compose-obiwan.sh
cd /out/obiwan-current
dumpimage -l jr-obiwan.itb > fit-inventory.txt
dumpimage -T flat_dt -p 0 -o fit-kernel.lz4 jr-obiwan.itb
lz4 -d -c fit-kernel.lz4 | sha256sum > FIT-EXTRACTED-KERNEL-SHA256SUMS
