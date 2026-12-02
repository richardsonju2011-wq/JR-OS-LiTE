/* SPDX-License-Identifier: MIT
 * Run only in the disposable Android guest; no host mounts or policy changes.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/android/binder.h>
#include <linux/memfd.h>
#include <stdio.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/vfs.h>
#include <unistd.h>

int main(void) {
    int fd = open("/dev/binder", O_RDWR | O_CLOEXEC);
    if (fd < 0) fd = open("/dev/binderfs/binder", O_RDWR | O_CLOEXEC);
    struct binder_version version = {0};
    int binder = fd >= 0 && ioctl(fd, BINDER_VERSION, &version) == 0;
    if (fd >= 0) close(fd);
    int memory = memfd_create("jr-android-test", MFD_CLOEXEC | MFD_ALLOW_SEALING);
    int sealed = memory >= 0 && write(memory, "test", 4) == 4 &&
        fcntl(memory, F_ADD_SEALS, F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) == 0;
    if (sealed) {
        errno = 0;
        sealed = write(memory, "x", 1) == -1 && errno == EPERM;
    }
    if (memory >= 0) close(memory);
    struct statfs fs;
    int binderfs = statfs("/dev/binderfs", &fs) == 0 && fs.f_type == 0x6c6f6f70;
    printf("{\"binder_ioctl\":%s,\"binder_protocol\":%d,\"sealed_memfd\":%s,\"binderfs_mounted\":%s}\n",
           binder ? "true" : "false", version.protocol_version,
           sealed ? "true" : "false", binderfs ? "true" : "false");
    return binder && sealed ? 0 : 1;
}
