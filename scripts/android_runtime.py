#!/usr/bin/env python3
"""Start, inspect or stop one opt-in crosvm session for a local Android guest."""

import argparse
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import stat
import subprocess
import sys
from uuid import uuid4


HOST_RESERVE_MIB = 768
STOP_TIMEOUT = 5


def runtime_path(requested):
    if requested is None:
        base = os.environ.get("XDG_RUNTIME_DIR")
        if not base:
            raise ValueError("set XDG_RUNTIME_DIR or supply --runtime-dir")
        requested = Path(base) / "jr-os-android"
    directory = Path(os.path.abspath(requested))
    control = directory / "123456789abc.sock"
    if len(os.fsencode(control)) >= 108:
        raise ValueError("use a shorter --runtime-dir for the Linux control socket")
    return directory


def private_directory(directory, create=False):
    if create:
        directory.mkdir(mode=0o700, exist_ok=True)
    try:
        metadata = directory.lstat()
    except FileNotFoundError:
        if not create:
            return False
        raise
    if (not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != os.getuid()
            or metadata.st_mode & 0o077):
        raise ValueError("runtime directory must be an owner-only directory owned by this user")
    return True


@contextmanager
def runtime_lock(directory, create=False):
    import fcntl

    if not private_directory(directory, create=create):
        yield None, False
        return
    flags = os.O_RDWR | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        descriptor = os.open(directory / "lock", flags | (os.O_CREAT if create else 0), 0o600)
    except FileNotFoundError:
        if create:
            raise
        yield None, False
        return
    try:
        metadata = os.fstat(descriptor)
        if (not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != os.getuid()
                or metadata.st_mode & 0o077 or metadata.st_nlink != 1):
            raise ValueError("runtime lock must be a private regular file")
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield descriptor, True
        else:
            yield descriptor, False
    finally:
        os.close(descriptor)


def socket_path(path):
    try:
        metadata = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISSOCK(metadata.st_mode) or metadata.st_uid != os.getuid():
        raise ValueError(f"expected a local socket owned by this user at {path}")
    return path


def active_control(directory):
    try:
        name = os.readlink(directory / "session")
    except FileNotFoundError:
        return None
    if re.fullmatch(r"[0-9a-f]{12}\.sock", name) is None:
        raise ValueError("invalid crosvm session reference")
    return directory / name


def probe_session(directory):
    with runtime_lock(directory) as (_, busy):
        control = active_control(directory)
        if busy:
            state = "running" if control and socket_path(control) else "starting"
        else:
            state = "unmanaged" if control else "stopped"
        return state, control


def session_status(directory):
    state, _ = probe_session(directory)
    return {"state": state, "guest_ready": None}


def check_kvm(memory_mib, cpus):
    if not 512 <= memory_mib <= 2048 or not 1 <= cpus <= 2:
        raise ValueError("guest resources must be 512–2048 MiB RAM and one or two vCPUs")
    if cpus > len(os.sched_getaffinity(0)):
        raise ValueError("requested vCPUs exceed this process's CPU affinity")
    with Path("/proc/meminfo").open(encoding="ascii") as memory:
        available_kib = next((int(line.split()[1]) for line in memory
                              if line.startswith("MemAvailable:")), 0)
    if available_kib < (memory_mib + HOST_RESERVE_MIB) * 1024:
        raise ValueError(f"guest needs {memory_mib} MiB plus a {HOST_RESERVE_MIB} MiB host reserve")
    kvm = Path("/dev/kvm")
    if not kvm.exists() or not stat.S_ISCHR(kvm.stat().st_mode) or not os.access(kvm, os.R_OK | os.W_OK):
        raise ValueError("crosvm requires accessible /dev/kvm on the Linux host")


def crosvm_path():
    executable = shutil.which("crosvm")
    if executable is None:
        raise ValueError("crosvm was not found on PATH")
    return executable


@contextmanager
def read_only_asset(path):
    # O_PATH opens a reference without opening the underlying device or FIFO.
    entry = os.open(path, os.O_PATH | os.O_CLOEXEC | os.O_NOFOLLOW)
    try:
        metadata = os.fstat(entry)
        if not stat.S_ISREG(metadata.st_mode) or not metadata.st_size:
            raise ValueError(f"guest asset must be a nonempty regular file: {path}")
        descriptor = os.open(f"/proc/self/fd/{entry}", os.O_RDONLY | os.O_CLOEXEC)
    finally:
        os.close(entry)
    try:
        yield descriptor
    finally:
        os.close(descriptor)


def validate_raw_disk(descriptor, path):
    # The pinned crosvm auto-detects these formats. Composite and QCOW can open
    # other host files, so accept raw disks only.
    header = os.pread(descriptor, 15, 0)
    signature = int.from_bytes(header[:4], "little")
    if (header.startswith((b"QFI\xfb", b"composite_disk\x1d"))
            or signature in (0xED26FF3A, 0xFD2FB528)
            or 0x184D2A50 <= signature <= 0x184D2A5F
            or os.fstat(descriptor).st_size % 512):
        raise ValueError(f"guest disk must be a sector-aligned raw image: {path}")


def build_command(executable, control, kernel, initrd, disks, args, wayland):
    command = [
        executable, "run", "--socket", str(control), "--mem", f"size={args.memory_mib}",
        "--cpus", str(args.cpus), "--no-usb",
    ]
    if wayland is not None:
        command.extend(["--gpu", "backend=2d", "--wayland-sock", str(wayland),
                        "--display-window-keyboard", "--display-window-mouse"])
    if initrd is not None:
        command.extend(["--initrd", f"/proc/self/fd/{initrd}"])
    for descriptor in disks:
        command.extend(["--block", f"path=/proc/self/fd/{descriptor},ro=true"])
    if args.kernel_params:
        command.extend(["--params", args.kernel_params])
    return [*command, f"/proc/self/fd/{kernel}"]


def request_stop(executable, control):
    subprocess.run([executable, "stop", str(control)], check=True,
                   timeout=STOP_TIMEOUT, stdin=subprocess.DEVNULL)


def stop_session(directory):
    state, control = probe_session(directory)
    if state == "running":
        try:
            request_stop(crosvm_path(), control)
        except (OSError, subprocess.CalledProcessError):
            if probe_session(directory)[1] == control:
                raise
        state = "stop-requested"
    elif state != "stopped":
        raise ValueError(f"cannot send stop while the session is {state}")
    return {"state": state, "guest_ready": None}


@contextmanager
def forward_shutdown():
    requested = False

    def interrupt(_signum, _frame):
        nonlocal requested
        requested = True

    previous = {sig: signal.signal(sig, interrupt) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        yield lambda: requested
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def wait_for_monitor(monitor, executable, control, shutdown_requested):
    while not shutdown_requested():
        try:
            return monitor.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            pass
    try:
        if socket_path(control):
            request_stop(executable, control)
        else:
            monitor.terminate()
        return monitor.wait(timeout=STOP_TIMEOUT)
    except (OSError, ValueError, subprocess.SubprocessError):
        monitor.kill()
        monitor.wait()
        return 130


def start_session(directory, args):
    check_kvm(args.memory_mib, args.cpus)
    executable = crosvm_path()
    control = directory / f"{uuid4().hex[:12]}.sock"
    wayland = None
    if args.wayland_socket is not None:
        wayland = socket_path(args.wayland_socket.absolute())
        if wayland is None or "," in str(wayland):
            raise ValueError("supply an existing Wayland socket path without a comma")
    with runtime_lock(directory, create=True) as (lock, busy), ExitStack() as assets:
        if busy:
            raise ValueError("an Android VM session is already starting or running")
        if active_control(directory):
            raise ValueError("a control reference exists without a managed session")
        kernel = assets.enter_context(read_only_asset(args.kernel))
        initrd = assets.enter_context(read_only_asset(args.initrd)) if args.initrd else None
        disks = []
        for path in args.disk:
            descriptor = assets.enter_context(read_only_asset(path))
            validate_raw_disk(descriptor, path)
            disks.append(descriptor)
        descriptors = [lock, kernel, *disks]
        if initrd is not None:
            descriptors.append(initrd)

        command = build_command(executable, control, kernel, initrd, disks, args, wayland)
        session = directory / "session"
        with forward_shutdown() as shutdown_requested:
            session.symlink_to(control.name)
            try:
                with subprocess.Popen(command, pass_fds=descriptors, start_new_session=True,
                                      stdin=subprocess.DEVNULL) as monitor:
                    return wait_for_monitor(monitor, executable, control, shutdown_requested)
            finally:
                session.unlink()
                if socket_path(control):
                    control.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-dir", type=Path,
                        help="private session directory (default: $XDG_RUNTIME_DIR/jr-os-android)")
    commands = parser.add_subparsers(dest="action", required=True)
    start = commands.add_parser("start", help="run the VM monitor in the foreground")
    start.add_argument("--kernel", required=True, type=Path)
    start.add_argument("--initrd", type=Path)
    start.add_argument("--disk", action="append", type=Path, default=[],
                       help="a read-only raw guest disk, repeat in guest enumeration order")
    start.add_argument("--kernel-params", help="guest kernel command line")
    start.add_argument("--memory-mib", type=int, default=1024)
    start.add_argument("--cpus", type=int, default=1)
    start.add_argument("--wayland-socket", type=Path, help="enable local 2D display and input")
    commands.add_parser("status", help="show monitor state as JSON")
    commands.add_parser("stop", help="request monitor exit via its private control socket")
    args = parser.parse_args()
    if platform.system() != "Linux":
        parser.exit(1, "Android runtime control requires Linux\n")
    try:
        directory = runtime_path(args.runtime_dir)
        if args.action == "start":
            returncode = start_session(directory, args)
            return 128 - returncode if returncode < 0 else returncode
        result = session_status(directory) if args.action == "status" else stop_session(directory)
        print(json.dumps(result))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Android runtime: {exc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
