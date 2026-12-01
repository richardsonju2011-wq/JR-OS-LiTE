"""Exercise JR desktop routing, local ADB and optional native widgets."""

import hashlib
import json
import os
from pathlib import Path
import socket
import struct
import tempfile
import tkinter
from threading import Thread
import unittest
from unittest.mock import Mock, patch

import android_apps
import desktop
import installer
from test_inspect_image import raw_image


class ProfileTests(unittest.TestCase):
    def test_guest_arguments_use_profile_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = Path(directory) / "profile.json"
            profile.write_text(json.dumps({
                "kernel": "guest kernel", "disks": ["system.img", "vendor.img"],
                "initrd": "guest.initrd", "cpus": 2, "memory_mib": 1536,
                "apps": [{"label": "Settings", "component": "com.android.settings/.Settings"}],
                "adb_serial": "127.0.0.1:5555",
            }), encoding="utf-8")
            config = desktop.read_profile(profile)
            self.assertEqual(config.apps, (("Settings", "com.android.settings/.Settings"),))
            self.assertEqual(config.serial, "127.0.0.1:5555")
            self.assertEqual(config.start_args[0], f"--kernel={profile.parent / 'guest kernel'}")
            self.assertIn(f"--disk={profile.parent / 'vendor.img'}", config.start_args)
            self.assertIn("--memory-mib=1536", config.start_args)

    def test_only_local_guest_serials_and_component_names(self):
        for serial in ("localhost:5555", "192.0.2.1:5555", "127.0.0.1:70000"):
            with self.subTest(serial=serial), self.assertRaises(ValueError):
                android_apps.check_serial(serial)
        for component in ("com.android/.Main;date", "-n 3", "com.android/Main #"):
            with self.subTest(component=component), self.assertRaises(ValueError):
                android_apps.check_component(component)

    def test_app_launch_requires_an_active_vm(self):
        profile = desktop.AndroidProfile((), "127.0.0.1:5555", ())
        with patch("desktop.runtime_status", return_value="stopped"):
            with patch("desktop.launch_activity") as launch:
                with self.assertRaisesRegex(ValueError, "Start the Android guest"):
                    desktop.open_guest_app(None, profile, "example/.Main")
                launch.assert_not_called()


class AdbTests(unittest.TestCase):
    def exchange(self, reply):
        client, server = socket.socketpair()
        self.addCleanup(client.close)
        self.addCleanup(server.close)
        captured = []

        def emulate():
            with server:
                stream = server.makefile("rb")
                for response in (b"OKAY", b"OKAY" + reply):
                    length = stream.read(4)
                    if not length:
                        return
                    captured.append(stream.read(int(length, 16)).decode("ascii"))
                    server.sendall(response)
                stream.close()

        worker = Thread(target=emulate, daemon=True)
        worker.start()
        self.addCleanup(worker.join, 2)
        return client, captured

    def test_explicit_transport_and_successful_activity(self):
        output = b"Starting: Intent\nStatus: ok\n"
        client, captured = self.exchange(struct.pack("<BI", 1, len(output)) + output
                                         + struct.pack("<BIB", 3, 1, 0))
        with patch("android_apps.socket.create_connection", return_value=client) as connect:
            android_apps.launch_activity("127.0.0.1:5555", "com.android/.Main$Menu")
        connect.assert_called_once_with(("127.0.0.1", 5037), timeout=2)
        self.assertEqual(captured, [
            "host:transport:127.0.0.1:5555",
            "shell,v2,raw:am start -W -a android.intent.action.MAIN "
            "-c android.intent.category.LAUNCHER -n 'com.android/.Main$Menu'",
        ])

    def test_guest_must_confirm_launch(self):
        client, _ = self.exchange(struct.pack("<BIB", 3, 1, 0))
        with patch("android_apps.socket.create_connection", return_value=client):
            with self.assertRaisesRegex(ValueError, "did not confirm"):
                android_apps.launch_activity("127.0.0.1:5555", "example/.Main")

    def test_oversized_packet_fails_without_read(self):
        client, _ = self.exchange(struct.pack("<BI", 1, 0xFFFFFFFF))
        with patch("android_apps.socket.create_connection", return_value=client):
            with self.assertRaisesRegex(ValueError, "oversized"):
                android_apps.launch_activity("127.0.0.1:5555", "example/.Main")


@unittest.skipUnless(os.environ.get("JR_TEST_GUI") == "1", "native display test is opt-in")
class GuiTests(unittest.TestCase):
    def test_native_installer_copies_disposable_image(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.bin"
            target = Path(directory) / "output.img"
            contents = raw_image()
            source.write_bytes(contents)
            window = tkinter.Tk()
            self.addCleanup(window.destroy)
            outcomes = []

            def find_widgets(parent):
                for child in parent.winfo_children():
                    yield child
                    yield from find_widgets(child)

            def wait_for_result():
                for widget in find_widgets(window):
                    if widget.winfo_class() == "TLabel" and widget.cget("textvariable"):
                        status = window.getvar(widget.cget("textvariable"))
                        if status.endswith("GPT and SHA-256 matched."):
                            outcomes.append(status)
                            window.quit()
                            return
                window.after(25, wait_for_result)

            def start_copy():
                button = next(widget for widget in find_widgets(window)
                              if widget.winfo_class() == "TButton"
                              and widget.cget("text") == "Create image file")
                button.invoke()
                self.assertFalse(target.exists())
                review = next(widget for widget in find_widgets(window)
                              if widget.winfo_class() == "TButton"
                              and widget.cget("text") == "Review selection")
                review.invoke()
                button = next(widget for widget in find_widgets(window)
                              if widget.winfo_class() == "TButton"
                              and widget.cget("text") == "Create image file")
                button.invoke()
                wait_for_result()

            window.after(0, start_copy)
            timeout = window.after(5000, window.quit)
            with patch("tkinter.Tk", return_value=window):
                installer.launch_installer(str(source), str(target),
                                           hashlib.sha256(contents).hexdigest())
            window.after_cancel(timeout)
            self.assertEqual(len(outcomes), 1)
            self.assertEqual(target.read_bytes(), contents)
            self.assertEqual(list(Path(directory).glob(".jr-install-*")), [])

    def test_native_tabs_and_no_startup_children(self):
        root = tkinter.Tk()
        self.addCleanup(root.destroy)
        profile = desktop.AndroidProfile(("--kernel=/guest/kernel",), None, ())
        process = Mock()
        process.poll.return_value = None
        with patch("desktop.platform.system", return_value="Linux"):
            with patch("desktop.subprocess.Popen", return_value=process) as spawn:
                ui = desktop.Desktop(root, profile, Path("guest-control"))
                root.update()
                spawn.assert_not_called()
                self.assertTrue(ui.pages["Home"].winfo_ismapped())
                ui.show("System")
                root.update()
                self.assertTrue(ui.pages["System"].winfo_ismapped())
                self.assertIn("Free workspace space", ui.details.get())
                ui.installer_button.invoke()
                spawn.assert_called_once_with(desktop.script_command("installer.py"))
                ui.show("Android")
                root.update()
                self.assertTrue(ui.pages["Android"].winfo_ismapped())
                ui.start_button.invoke()
                self.assertEqual(spawn.call_count, 2)
                self.assertIn("--kernel=/guest/kernel", spawn.call_args.args[0])
                ui.start_button.invoke()
                self.assertEqual(spawn.call_count, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
