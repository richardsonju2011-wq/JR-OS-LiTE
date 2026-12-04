/* SPDX-License-Identifier: LGPL-2.1-or-later */
#define _GNU_SOURCE
#include <stdlib.h>
#include <sys/statvfs.h>
#include <sys/ioctl.h>
#include <termios.h>
#include <poll.h>
#include "systemd-jr-mount.h"
#define CHECK(expr) do { if (!(expr)) { perror(#expr); return 1; } } while (0)
int main(void) {
        char path[] = "/run/jr-mount-regression-XXXXXX", name[512], victim[512], moved[512], link[1024];
        int fd, file;
        CHECK(mkdtemp(path));
        snprintf(name, sizeof(name), "%s/target", path);
        snprintf(victim, sizeof(victim), "%s/victim", path);
        snprintf(moved, sizeof(moved), "%s/moved", path);
        snprintf(link, sizeof(link), "%s/link", path);
        CHECK(mkdir(name, 0700) == 0 && mkdir(victim, 0700) == 0);
        CHECK(jr_mount_nofollow("none", name, "tmpfs", MS_NOSUID | MS_NODEV, "size=1m") == 0);
        CHECK(umount(name) == 0);
        /* systemd's standard devpts source is a pseudo-filesystem label,
         * not a file to reopen below the pinned mount target. Missing paths
         * must still fail; the real devpts instance must allocate working
         * master/slave terminals without relaxing target or mount policy. */
        int pty_old_cwd = open(".", O_PATH | O_CLOEXEC);
        CHECK(pty_old_cwd >= 0 && chdir(path) == 0);
        errno = 0;
        CHECK(jr_mount_nofollow("missing-devpts-source", name, "devpts",
              MS_NOSUID | MS_NOEXEC, "newinstance,ptmxmode=0666,mode=0620") < 0 && errno == ENOENT);
        CHECK(jr_mount_nofollow("devpts", name, "devpts", MS_NOSUID | MS_NOEXEC,
              "newinstance,ptmxmode=0666,mode=0620") == 0);
        snprintf(link, sizeof(link), "%s/ptmx", name);
        int pty_master = open(link, O_RDWR | O_NOCTTY | O_CLOEXEC);
        CHECK(pty_master >= 0 && grantpt(pty_master) == 0 && unlockpt(pty_master) == 0);
        int pty_slave = ioctl(pty_master, TIOCGPTPEER, O_RDWR | O_NOCTTY | O_CLOEXEC);
        CHECK(pty_slave >= 0);
        struct termios pty_mode;
        CHECK(tcgetattr(pty_slave, &pty_mode) == 0);
        cfmakeraw(&pty_mode);
        CHECK(tcsetattr(pty_slave, TCSANOW, &pty_mode) == 0);
        CHECK(write(pty_master, "JR", 2) == 2);
        struct pollfd pty_poll = {.fd = pty_slave, .events = POLLIN};
        CHECK(poll(&pty_poll, 1, 1000) == 1);
        char pty_data[2];
        CHECK(read(pty_slave, pty_data, 2) == 2 && memcmp(pty_data, "JR", 2) == 0);
        close(pty_slave); close(pty_master);
        struct statvfs pty_flags;
        CHECK(statvfs(name, &pty_flags) == 0);
        CHECK((pty_flags.f_flag & (ST_NOSUID | ST_NOEXEC)) == (ST_NOSUID | ST_NOEXEC));
        CHECK(umount(name) == 0 && fchdir(pty_old_cwd) == 0); close(pty_old_cwd);
        puts("JR_DEVPTS_PINNED_MOUNT_PTY_PASSED");
        snprintf(link, sizeof(link), "%s/link", path);
        CHECK(symlink(name, link) == 0);
        errno = 0;
        CHECK(jr_mount_nofollow("none", link, "tmpfs", 0, NULL) < 0 && errno == ELOOP);
        char parent_link[512];
        snprintf(parent_link, sizeof(parent_link), "%s/link/..", path);
        errno = 0;
        CHECK(jr_mount_nofollow("none", parent_link, "tmpfs", 0, NULL) < 0 && errno == ELOOP);
        CHECK(unlink(link) == 0);

        /* Replay the systemd proc-fd operation: the unchanged kernel must deny it. */
        fd = jr_open_mount_target(name); CHECK(fd >= 0);
        snprintf(link, sizeof(link), "/proc/self/fd/%d", fd);
        errno = 0;
        CHECK(mount("none", link, "tmpfs", 0, NULL) < 0 && errno == ELOOP);
        /* Deterministic rename race: the originally pinned object, not the
         * replacement symlink's victim, must receive the mount. */
        CHECK(rename(name, moved) == 0 && symlink(victim, name) == 0);
        CHECK(jr_mount_pinned("none", fd, "tmpfs", 0, "size=1m") == 0);
        close(fd);
        snprintf(link, sizeof(link), "%s/marker", moved);
        file = open(link, O_CREAT | O_WRONLY | O_CLOEXEC, 0600); CHECK(file >= 0); close(file);
        snprintf(link, sizeof(link), "%s/marker", victim);
        CHECK(access(link, F_OK) < 0 && errno == ENOENT);
        CHECK(umount(moved) == 0);
        CHECK(unlink(name) == 0);

        snprintf(name, sizeof(name), "%s/source-file", path);
        snprintf(link, sizeof(link), "%s/target-file", path);
        file = open(name, O_CREAT | O_WRONLY | O_CLOEXEC, 0600); CHECK(file >= 0);
        CHECK(write(file, "JR", 2) == 2); close(file);
        file = open(link, O_CREAT | O_WRONLY | O_CLOEXEC, 0600); CHECK(file >= 0); close(file);
        CHECK(jr_mount_nofollow(name, link, NULL, MS_BIND, NULL) == 0);
        file = open(link, O_RDONLY | O_CLOEXEC); CHECK(file >= 0);
        char data[2]; CHECK(read(file, data, 2) == 2 && memcmp(data, "JR", 2) == 0); close(file);
        errno = 0;
        CHECK(jr_mount_nofollow(NULL, link, NULL, MS_BIND | MS_REMOUNT | MS_RDONLY, NULL) < 0 && errno == EACCES);
        CHECK(jr_mount_nofollow(NULL, link, NULL, MS_BIND | MS_REMOUNT | MS_RDONLY | MS_NOSUID | MS_NODEV | MS_NOEXEC, NULL) == 0);
        errno = 0; file = open(link, O_WRONLY | O_CLOEXEC);
        CHECK(file < 0 && errno == EROFS);
        CHECK(umount(link) == 0);
        CHECK(unlink(name) == 0);
        CHECK(mknod(name, S_IFCHR | 0000, 0) == 0);
        CHECK(jr_mount_nofollow(name, link, NULL, MS_BIND, NULL) == 0);
        CHECK(jr_mount_nofollow(NULL, link, NULL, MS_BIND | MS_REMOUNT | MS_RDONLY | MS_NOSUID | MS_NOEXEC, NULL) == 0);
        struct statvfs mask_flags;
        CHECK(statvfs(link, &mask_flags) == 0);
        CHECK((mask_flags.f_flag & (ST_RDONLY | ST_NOSUID | ST_NODEV | ST_NOEXEC)) ==
              (ST_RDONLY | ST_NOSUID | ST_NODEV | ST_NOEXEC));
        errno = 0; file = open(link, O_RDONLY | O_CLOEXEC);
        CHECK(file < 0 && errno == EACCES);
        CHECK(umount(link) == 0);
        /* Relative-source regression: a missing source must not be found
         * under the worker's target cwd. Existing sources stay caller-relative. */
        int old_cwd = open(".", O_PATH | O_CLOEXEC);
        CHECK(old_cwd >= 0 && chdir(path) == 0);
        CHECK(mkdir("anchor-target", 0700) == 0);
        CHECK(mkdir("anchor-target/missing-source", 0700) == 0);
        errno = 0;
        CHECK(jr_mount_nofollow("missing-source", "anchor-target", NULL, MS_BIND, NULL) < 0 && errno == ENOENT);
        CHECK(jr_mount_nofollow("victim", "anchor-target", NULL, MS_BIND, NULL) == 0);
        struct stat anchored, original;
        CHECK(stat("anchor-target", &anchored) == 0 && stat("victim", &original) == 0);
        CHECK(anchored.st_ino == original.st_ino && anchored.st_dev == original.st_dev);
        CHECK(umount("anchor-target") == 0);
        CHECK(fchdir(old_cwd) == 0); close(old_cwd);
        puts("JR_SECURE_MOUNT_REGRESSION_PASSED");
        return 0;
}
