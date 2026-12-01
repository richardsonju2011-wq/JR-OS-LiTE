// SPDX-License-Identifier: GPL-2.0-only
// VM-only probe: pass the original target directly to mount(2), without the
// mount utility's path canonicalization or newer mount API selection.
#include <stdio.h>
#include <sys/mount.h>
int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    if (mount("none", argv[1], "tmpfs", 0, NULL) != 0) {
        perror("JR mount(2) probe");
        return 1;
    }
    return 0;
}
