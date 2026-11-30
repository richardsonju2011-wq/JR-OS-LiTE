#!/usr/bin/env python3
"""Test the Android monitor controller with synthetic guest files."""

from argparse import Namespace
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import android_runtime as runtime


FAKE_CROSVM = """#!/usr/bin/env python3
import os
import socket
import sys
from pathlib import Path

args = sys.argv[1:]
if args[0] == 'stop':
    with socket.socket(socket.AF_UNIX) as client:
        client.connect(args[1])
        client.sendall(b'stop')
    sys.exit(0)

assert args[:2] == ['run', '--socket']
assert '--disable-sandbox' not in args
assert '--no-usb' in args
assert '--net' not in args
kernel = args[-1]
initrd = args[args.index('--initrd') + 1]
disk_flags = args[args.index('--block') + 1]
disk, readonly = disk_flags.removeprefix('path=').split(',')
assert readonly == 'ro=true'
for path, expected in [(kernel, b'kernel'), (initrd, b'initrd'), (disk, b'disk')]:
    descriptor = int(path.rsplit('/', 1)[1])
    assert os.pread(descriptor, len(expected), 0) == expected
    try:
        os.write(descriptor, b'x')
    except OSError:
        pass
    else:
        raise AssertionError('guest asset is writable')

with socket.socket(socket.AF_UNIX) as server:
    server.bind(args[2])
    server.listen()
    connection, _ = server.accept()
    with connection:
        assert connection.recv(4) == b'stop'
# Leave the socket in place to exercise supervisor cleanup.
"""


class AndroidRuntimeTests(unittest.TestCase):
    def test_launch_uses_read_only_virtual_devices(self):
        options = Namespace(memory_mib=1024, cpus=1, kernel_params="root=/dev/vda ro")
        command = runtime.build_command("crosvm", Path("/tmp/control"), 3, 4, [5, 6],
                                        options, Path("/tmp/wayland"))
        self.assertEqual(command[:2], ["crosvm", "run"])
        self.assertEqual(command[-1], "/proc/self/fd/3")
        self.assertIn("/proc/self/fd/4", command)
        self.assertIn("size=1024", command)
        self.assertIn("path=/proc/self/fd/5,ro=true", command)
        self.assertIn("path=/proc/self/fd/6,ro=true", command)
        self.assertIn("root=/dev/vda ro", command)
        self.assertIn("backend=2d", command)
        self.assertIn("--display-window-keyboard", command)
        self.assertFalse({"--disable-sandbox", "--net", "--shared-dir", "--cid"} & set(command))

    def test_host_resource_caps(self):
        for memory, cpus in ((256, 1), (4096, 1), (1024, 3)):
            with self.subTest(memory=memory, cpus=cpus):
                with self.assertRaisesRegex(ValueError, "guest resources"):
                    runtime.check_kvm(memory, cpus)

    def test_requires_short_local_runtime_path(self):
        with self.assertRaisesRegex(ValueError, "shorter"):
            runtime.runtime_path(Path("a" * 130))

    def test_stop_targets_the_observed_session(self):
        old_control = Path("111111111111.sock")
        next_control = Path("222222222222.sock")
        with patch("android_runtime.probe_session",
                   side_effect=[("running", old_control), ("running", next_control)]):
            with patch("android_runtime.crosvm_path", return_value="crosvm"):
                with patch("android_runtime.request_stop", side_effect=FileNotFoundError) as stop:
                    self.assertEqual(runtime.stop_session(Path("."))["state"], "stop-requested")
        stop.assert_called_once_with("crosvm", old_control)


@unittest.skipUnless(platform.system() == "Linux", "requires Linux descriptors and sockets")
class LinuxRuntimeTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory(prefix="jr-and-")
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.directory = self.root / "session"
        for filename in ("kernel", "initrd", "disk"):
            data = filename.encode("ascii")
            (self.root / filename).write_bytes(data.ljust(512, b"\0") if filename == "disk" else data)
        fake = self.root / "crosvm"
        fake.write_text(FAKE_CROSVM, encoding="utf-8")
        fake.chmod(0o700)
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ["PATH"]).start()

    def start_fake(self):
        source = str(Path(runtime.__file__).resolve().parent)
        runner = (
            f"import sys; sys.path.insert(0, {source!r}); import android_runtime as runtime; "
            "runtime.check_kvm = lambda memory, cpus: None; raise SystemExit(runtime.main())"
        )
        monitor = subprocess.Popen(
            [sys.executable, "-B", "-c", runner, "--runtime-dir", str(self.directory), "start",
             "--kernel", str(self.root / "kernel"), "--initrd", str(self.root / "initrd"),
             "--disk", str(self.root / "disk")],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        self.addCleanup(self.close_monitor, monitor)
        for _ in range(100):
            if runtime.session_status(self.directory)["state"] == "running":
                return monitor
            if monitor.poll() is not None:
                self.fail(f"mock monitor exited early: {monitor.stderr.read()}")
            time.sleep(0.05)
        self.fail("mock monitor did not open a control socket")

    def close_monitor(self, monitor):
        if monitor.poll() is None:
            monitor.terminate()
        monitor.communicate(timeout=12)

    def test_foreground_session_starts_once_and_stops(self):
        self.assertEqual(runtime.session_status(self.directory)["state"], "stopped")
        self.assertFalse(self.directory.exists())
        monitor = self.start_fake()
        self.assertEqual(runtime.session_status(self.directory),
                         {"state": "running", "guest_ready": None})
        with patch("android_runtime.check_kvm"):
            with self.assertRaisesRegex(ValueError, "already starting or running"):
                runtime.start_session(self.directory, Namespace(memory_mib=1024, cpus=1,
                                                                wayland_socket=None))
        self.assertEqual(runtime.stop_session(self.directory)["state"], "stop-requested")
        _, error = monitor.communicate(timeout=5)
        self.assertEqual(monitor.returncode, 0, error)
        self.assertEqual(runtime.session_status(self.directory)["state"], "stopped")
        self.assertEqual(runtime.stop_session(self.directory)["state"], "stopped")
        self.assertEqual(list(self.directory.glob("*.sock")), [])

    def test_terminate_supervisor_requests_monitor_stop(self):
        monitor = self.start_fake()
        monitor.terminate()
        _, error = monitor.communicate(timeout=8)
        self.assertEqual(monitor.returncode, 0, error)
        self.assertEqual(runtime.session_status(self.directory)["state"], "stopped")

    def test_rejects_device_link_and_directory_inputs(self):
        link = self.root / "link"
        link.symlink_to(self.root / "disk")
        for candidate in (Path("/dev/null"), self.root, link):
            with self.subTest(candidate=candidate):
                with self.assertRaisesRegex(ValueError, "nonempty regular file"):
                    with runtime.read_only_asset(candidate):
                        self.fail("non-regular input was opened")

    def test_rejects_recognized_non_raw_disk_formats(self):
        path = self.root / "disk"
        for header in (b"composite_disk\x1d", b"QFI\xfb", b"\x3a\xff\x26\xed",
                       b"\x28\xb5\x2f\xfd", b"\x5f\x2a\x4d\x18"):
            with self.subTest(header=header):
                path.write_bytes(header.ljust(512, b"\0"))
                with runtime.read_only_asset(path) as descriptor:
                    with self.assertRaisesRegex(ValueError, "sector-aligned raw"):
                        runtime.validate_raw_disk(descriptor, path)

    def test_rejects_untrusted_or_unmanaged_session(self):
        self.directory.mkdir(mode=0o755)
        with self.assertRaisesRegex(ValueError, "owner-only"):
            runtime.session_status(self.directory)
        self.directory.chmod(0o700)
        (self.directory / "session").symlink_to("123456789abc.sock")
        self.assertEqual(runtime.session_status(self.directory)["state"], "unmanaged")
        with self.assertRaisesRegex(ValueError, "unmanaged"):
            runtime.stop_session(self.directory)


if __name__ == "__main__":
    unittest.main(verbosity=2)
