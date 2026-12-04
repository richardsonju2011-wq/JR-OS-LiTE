/* SPDX-License-Identifier: LGPL-2.1-or-later */
/* JR systemd mount compatibility. Linux >= 5.12; no insecure fallback. */
#pragma once
#include <errno.h>
#include <fcntl.h>
#include <linux/openat2.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

static int jr_open_mount_target(const char *target) {
        struct open_how how = {
                .flags = O_PATH | O_CLOEXEC,
                .resolve = RESOLVE_NO_SYMLINKS | RESOLVE_NO_MAGICLINKS,
        };
        return syscall(SYS_openat2, AT_FDCWD, target, &how, sizeof(how));
}

static int jr_mount_pinned(const char *source, int target_fd, const char *type,
                           unsigned long flags, const void *data) {
        struct stat st;
        int r, saved;
        if (fstat(target_fd, &st) < 0)
                return -1;
        if (!S_ISDIR(st.st_mode)) {
                /* File bind mounts cannot use fchdir(). Keep both ends pinned
                 * with the fd-based kernel mount API instead. */
                if ((flags & (MS_BIND | MS_REMOUNT)) == (MS_BIND | MS_REMOUNT)) {
                        struct mount_attr attr = {0};
                        /* mount_setattr does not call the legacy ChromiumOS
                         * sb_mount hook. Never use it to relax unsafe-mount
                         * flags, even for callers in a nested user namespace. */
                        const unsigned long safe = MS_NOSUID | MS_NODEV | MS_NOEXEC;
                        if ((flags & safe) != safe) {
                                /* systemd masks kernel-log nodes using mode-000
                                 * inaccessible inodes. Adding all safe flags to
                                 * that read-only mask strengthens the sandbox;
                                 * never grant an unsafe remount as an exception. */
                                int mask = (st.st_mode & 07777) == 0 && (flags & MS_RDONLY) &&
                                        ((S_ISREG(st.st_mode) && st.st_size == 0) ||
                                         ((S_ISCHR(st.st_mode) || S_ISBLK(st.st_mode)) && st.st_rdev == 0) ||
                                         S_ISFIFO(st.st_mode) || S_ISSOCK(st.st_mode));
                                if (!mask) { errno = EACCES; return -1; }
                                flags |= safe;
                        }
                        const unsigned long supported = MS_BIND | MS_REMOUNT | MS_RDONLY |
                                MS_NOSUID | MS_NODEV | MS_NOEXEC | MS_NOATIME |
                                MS_NODIRATIME | MS_RELATIME | MS_STRICTATIME | MS_NOSYMFOLLOW;
                        if (flags & ~supported) { errno = EOPNOTSUPP; return -1; }
                        attr.attr_clr = MOUNT_ATTR_RDONLY | MOUNT_ATTR_NOSUID |
                                MOUNT_ATTR_NODEV | MOUNT_ATTR_NOEXEC | MOUNT_ATTR_NODIRATIME |
                                MOUNT_ATTR_NOSYMFOLLOW | MOUNT_ATTR__ATIME;
                        if (flags & MS_RDONLY) attr.attr_set |= MOUNT_ATTR_RDONLY;
                        if (flags & MS_NOSUID) attr.attr_set |= MOUNT_ATTR_NOSUID;
                        if (flags & MS_NODEV) attr.attr_set |= MOUNT_ATTR_NODEV;
                        if (flags & MS_NOEXEC) attr.attr_set |= MOUNT_ATTR_NOEXEC;
                        if (flags & MS_NODIRATIME) attr.attr_set |= MOUNT_ATTR_NODIRATIME;
                        if (flags & MS_NOSYMFOLLOW) attr.attr_set |= MOUNT_ATTR_NOSYMFOLLOW;
                        if (flags & MS_NOATIME) attr.attr_set |= MOUNT_ATTR_NOATIME;
                        else if (flags & MS_STRICTATIME) attr.attr_set |= MOUNT_ATTR_STRICTATIME;
                        return syscall(SYS_mount_setattr, target_fd, "", AT_EMPTY_PATH,
                                       &attr, sizeof(attr));
                }
                if (flags & (MS_BIND | MS_MOVE)) {
                        unsigned int tree_flags = OPEN_TREE_CLOEXEC;
                        int tree;
                        if (!source) { errno = EINVAL; return -1; }
                        if (flags & MS_BIND) tree_flags |= OPEN_TREE_CLONE;
                        if (flags & MS_REC) tree_flags |= AT_RECURSIVE;
                        tree = syscall(SYS_open_tree, AT_FDCWD, source, tree_flags);
                        if (tree < 0) return -1;
                        r = syscall(SYS_move_mount, tree, "", target_fd, "",
                                    MOVE_MOUNT_F_EMPTY_PATH | MOVE_MOUNT_T_EMPTY_PATH);
                        saved = errno; close(tree); errno = saved;
                        return r;
                }
                errno = ENOTDIR;
                return -1;
        }

        /* A fork gives the worker a private cwd, but the same mount namespace.
         * The parent never changes cwd. "." resolves the pinned directory,
         * including after a rename; no path is reopened or canonicalized. */
        int error_pipe[2], source_fd = -1, child_error = EIO, status = 0;
        char source_path[64];
        pid_t child;
        ssize_t count;
        if (source && source[0] != '/') {
                source_fd = open(source, O_PATH | O_CLOEXEC);
                if (source_fd >= 0) {
                        snprintf(source_path, sizeof(source_path), "/proc/self/fd/%d", source_fd);
                        source = source_path;
                } else {
                        /* Never reinterpret a missing relative path beneath
                         * the target cwd. Only known pseudo-filesystem labels
                         * may remain unresolved strings; no path fallback. */
                        static const char *const pseudo[] = {
                                "proc", "sysfs", "devtmpfs", "devpts", "tmpfs", "ramfs", "securityfs",
                                "selinuxfs", "bpf", "debugfs", "tracefs", "configfs", "cgroup",
                                "cgroup2", "mqueue", "hugetlbfs", "pstore", "efivarfs",
                                "fusectl", "binfmt_misc",
                        };
                        int allowed = 0;
                        if (!(flags & (MS_BIND | MS_MOVE)) && type &&
                            (strcmp(source, "none") == 0 || strcmp(source, type) == 0))
                                for (unsigned int i = 0; i < sizeof(pseudo)/sizeof(pseudo[0]); i++)
                                        if (strcmp(type, pseudo[i]) == 0) allowed = 1;
                        if (!allowed) return -1;
                }
        }
        if (pipe2(error_pipe, O_CLOEXEC) < 0) {
                saved = errno; if (source_fd >= 0) close(source_fd); errno = saved; return -1;
        }
        child = fork();
        if (child == 0) {
                close(error_pipe[0]);
                child_error = 0;
                if (fchdir(target_fd) < 0 || mount(source, ".", type, flags, data) < 0)
                        child_error = errno;
                do { count = write(error_pipe[1], &child_error, sizeof(child_error)); }
                while (count < 0 && errno == EINTR);
                _exit(count == (ssize_t) sizeof(child_error) ? 0 : 1);
        }
        saved = errno;
        close(error_pipe[1]);
        if (source_fd >= 0) close(source_fd);
        if (child < 0) { close(error_pipe[0]); errno = saved; return -1; }
        do { count = read(error_pipe[0], &child_error, sizeof(child_error)); }
        while (count < 0 && errno == EINTR);
        close(error_pipe[0]);
        do { r = waitpid(child, &status, 0); } while (r < 0 && errno == EINTR);
        if (count != (ssize_t) sizeof(child_error) || r != child || !WIFEXITED(status) || WEXITSTATUS(status)) {
                errno = EIO; return -1;
        }
        if (child_error) { errno = child_error; return -1; }
        return 0;
}

static int jr_mount_nofollow(const char *source, const char *target, const char *type,
                            unsigned long flags, const void *data) {
        int fd = jr_open_mount_target(target), r, saved;
        if (fd < 0) return -1;
        r = jr_mount_pinned(source, fd, type, flags, data);
        saved = errno; close(fd); errno = saved;
        return r;
}
