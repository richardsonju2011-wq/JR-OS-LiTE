#!/usr/bin/env python3
"""Run the JR OS Lite user-space desktop."""

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import platform
from queue import Empty, SimpleQueue
import shutil
import subprocess
import sys
import tempfile
from threading import Thread
import tkinter as tk
from tkinter import ttk

from android_apps import check_component, check_serial, launch_activity
from build_metadata import label as build_label


HERE = Path(__file__).resolve().parent
PROFILE_LIMIT = 16 * 1024
BACKGROUND = "#121820"
PANEL = "#1d2732"
TEXT = "#edf4f6"
ACCENT = "#75d6c9"
MUTED = "#acbdc6"


@dataclass(frozen=True)
class AndroidProfile:
    start_args: tuple
    serial: str | None
    apps: tuple
    runtime_script: str = "android_runtime.py"
    runtime_options: tuple = ()
    adb_server_port: int = 5037


def read_profile(path):
    with path.open("rb") as source:
        data = source.read(PROFILE_LIMIT + 1)
    if len(data) > PROFILE_LIMIT:
        raise ValueError("Android profile exceeds 16 KiB")
    profile = json.loads(data)
    allowed = {"kernel", "initrd", "disks", "kernel_params", "memory_mib",
               "cpus", "wayland_socket", "adb_serial", "apps", "backend", "sdk_root", "avd", "adb_server_port", "headless", "accel", "compact_display"}
    if not isinstance(profile, dict) or profile.keys() - allowed:
        raise ValueError("Expected an Android profile with supported settings")

    def local_path(value):
        if not isinstance(value, str) or not value or "\0" in value:
            raise ValueError("Android guest paths must be nonempty strings")
        return str(path.parent / value)

    backend = profile.get("backend", "crosvm")
    if backend not in ("crosvm", "sdk-emulator-development"):
        raise ValueError("Unknown Android backend")
    if backend == "sdk-emulator-development":
        if profile.keys() - {"backend", "sdk_root", "avd", "memory_mib", "cpus", "adb_serial", "adb_server_port", "apps", "headless", "accel", "compact_display"}:
            raise ValueError("Emulator profile contains unsupported guest settings")
        from android_emulator import command
        avd = profile.get("avd")
        headless = profile.get("headless", False)
        if type(headless) is not bool:
            raise ValueError("headless must be a boolean")
        accel = profile.get("accel", "auto")
        compact = profile.get('compact_display', False)
        command("emulator", avd or "", profile.get("memory_mib", 2560), profile.get("cpus", 2), headless, accel, compact)
        options = (f"--sdk-root={local_path(profile.get('sdk_root'))}",)
        args = [f"--avd={avd}"]
        args.append(f"--accel={accel}")
        if headless: args.append("--headless")
        if compact: args.append('--compact-display')
    else:
        options = ()
        args = [f"--kernel={local_path(profile.get('kernel'))}"]
    disks = profile.get("disks", [])
    if backend == "crosvm" and (not isinstance(disks, list) or not 1 <= len(disks) <= 8):
        raise ValueError("Android profile must list one to eight guest disks")
    args.extend(f"--disk={local_path(disk)}" for disk in disks)
    for field in ("initrd", "wayland_socket"):
        if field in profile:
            args.append(f"--{field.replace('_', '-')}={local_path(profile[field])}")
    for field in ("memory_mib", "cpus"):
        if field in profile:
            value = profile[field]
            if type(value) is not int or value < 1:
                raise ValueError(f"{field} must be a positive integer")
            args.append(f"--{field.replace('_', '-')}={value}")
    params = profile.get("kernel_params")
    if params is not None:
        if not isinstance(params, str) or "\0" in params:
            raise ValueError("kernel_params must be a string")
        args.append(f"--kernel-params={params}")

    serial = profile.get("adb_serial")
    if serial is not None:
        check_serial(serial)
    entries = profile.get("apps", [])
    if not isinstance(entries, list) or len(entries) > 50:
        raise ValueError("Android profile can list up to 50 apps")
    apps = []
    for app in entries:
        if (not isinstance(app, dict) or set(app) != {"label", "component"}
                or not isinstance(app["label"], str)
                or not 1 <= len(app["label"].strip()) <= 80
                or not app["label"].isprintable()):
            raise ValueError("Each Android app needs a short label and a component")
        check_component(app["component"])
        apps.append((app["label"].strip(), app["component"]))
    port = profile.get("adb_server_port", 5038 if backend == "sdk-emulator-development" else 5037)
    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError("Invalid ADB server port")
    if backend == "sdk-emulator-development" and (port != 5038 or serial != "127.0.0.1:5555"):
        raise ValueError("Emulator requires private ADB port 5038 and loopback guest port 5555")
    return AndroidProfile(tuple(args), serial, tuple(apps),
                          "android_emulator.py" if backend == "sdk-emulator-development" else "android_runtime.py",
                          options, port)


def script_command(filename, *args):
    return [sys.executable, "-B", str(HERE / filename), *args]


def runtime_command(runtime_dir, action, *args, profile=None):
    options = ["--runtime-dir", str(runtime_dir)] if runtime_dir is not None else []
    return script_command(profile.runtime_script if profile else "android_runtime.py",
                          *(profile.runtime_options if profile else ()), *options, action, *args)


def runtime_status(runtime_dir, profile=None):
    result = call_runtime(runtime_dir, "status", profile)
    status = json.loads(result)
    state = status.get("state") if isinstance(status, dict) else None
    if state not in ("stopped", "starting", "running", "unmanaged"):
        raise ValueError("Android runtime returned an unknown state")
    return state


def startup_status(runtime_dir, profile=None):
    status = json.loads(call_runtime(runtime_dir, 'status', profile))
    state = status.get('state')
    if state not in ('starting', 'running', 'stopped', 'unmanaged'):
        raise ValueError('Android runtime returned an unknown state')
    elapsed = status.get('elapsed_seconds')
    if state == 'starting' and isinstance(elapsed, (float, int)) and elapsed >= 0:
        stage = status.get('stage')
        if stage not in ('Waiting for Android boot completion', 'Waiting for Android first-user provisioning'):
            stage = 'Waiting for Android boot completion'
        return f'Android starting: {stage} ({elapsed:.0f} s)'
    if state == 'running' and status.get('guest_ready') is not True:
        return 'Android VM running; guest readiness is not verified'
    return f'Android {state}'


def call_runtime(runtime_dir, action, profile=None):
    result = subprocess.run(runtime_command(runtime_dir, action, profile=profile), stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, timeout=12, check=False)
    if result.returncode:
        raise ValueError((result.stderr or result.stdout).strip()[-300:]
                         or f"Android runtime exited with code {result.returncode}")
    return result.stdout


def open_guest_app(runtime_dir, profile, component):
    if runtime_status(runtime_dir, profile) != "running":
        raise ValueError("Start the Android guest first")
    launch_activity(profile.serial, component, server_port=profile.adb_server_port)


def system_snapshot():
    free_gib = shutil.disk_usage(Path.cwd()).free / 1024**3
    times = os.times()
    memory = ''
    try:
        fields = dict(line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())
        memory = f"RAM available / total   {int(fields['MemAvailable'].split()[0])//1024} / {int(fields['MemTotal'].split()[0])//1024} MiB\n"
        memory += 'Load averages   '+Path('/proc/loadavg').read_text().split(' /')[0].strip()+'\n'
    except (OSError,KeyError,ValueError): pass
    return (f"{platform.system()}  {platform.machine()}\n"
            + memory +
            f"Logical processors   {os.cpu_count() or 'Unknown'}\n"
            f"Free workspace space   {free_gib:.1f} GiB\n"
            f"JR process CPU time   {times.user + times.system:.2f} s")


def android_requirements():
    return (f"Host: {platform.system()} / {platform.machine()}\n"
            f"crosvm executable: {'found' if shutil.which('crosvm') else 'missing'}\n"
            f"KVM device: {'present' if Path('/dev/kvm').exists() else 'missing'}\n"
            f"Wayland session: {'reported' if os.environ.get('WAYLAND_DISPLAY') else 'not reported'}\n"
            "Metadata only. KVM access, guest boot and graphics remain untested.\n"
            "Android was not started.")


class Desktop:
    def __init__(self, root, profile, runtime_dir):
        self.root = root
        self.profile = profile
        self.runtime_dir = runtime_dir
        self.guest = None
        self.guest_errors = None
        self.guest_ready_reported = False
        self.installer = None
        self.results = SimpleQueue()
        self.busy = False
        self.linux = platform.system() == "Linux"
        self.message = tk.StringVar(root, "Ready")
        self.details = tk.StringVar(root)
        self.buttons = []
        self.pages = {}

        root.title("JR OS Lite")
        root.geometry("760x490")
        root.minsize(610, 400)
        root.configure(background=BACKGROUND)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TButton", padding=(14, 8), background=PANEL, foreground=TEXT,
                        bordercolor="#3e5261", lightcolor=PANEL, darkcolor=PANEL)
        style.map("TButton", background=[("active", "#304655"), ("disabled", BACKGROUND)],
                  foreground=[("disabled", MUTED)])
        style.configure("JR.TFrame", background=BACKGROUND)
        style.configure("JR.TLabel", background=BACKGROUND, foreground=TEXT)
        style.configure("Title.JR.TLabel", font=("TkDefaultFont", 24, "bold"))
        style.configure("Mark.JR.TLabel", foreground=ACCENT, font=("TkDefaultFont", 13, "bold"))
        style.configure("Muted.JR.TLabel", foreground=MUTED)

        top = ttk.Frame(root, style="JR.TFrame", padding=(26, 16))
        top.pack(fill="x")
        ttk.Label(top, text="JR  /  OS Lite", style="Mark.JR.TLabel").pack(side="left")
        for name in ("Home", "Android", "System"):
            ttk.Button(top, text=name, command=lambda page=name: self.show(page)).pack(
                side="right", padx=(8, 0))

        self.body = ttk.Frame(root, style="JR.TFrame", padding=(26, 15))
        self.body.pack(fill="both", expand=True)
        home = self.page("Home", "Your desktop. On your terms.")
        ttk.Label(home, text=build_label() + "\n"
                  "Physical hardware qualification is pending.",
                  style="Muted.JR.TLabel").pack(anchor="w", pady=(0, 12))
        ttk.Label(home, text="First steps: review system information, then explore Android\n"
                  "when a compatible guest is available. Android starts only on request.",
                  style="JR.TLabel").pack(anchor="w", pady=(0, 12))
        ttk.Button(home, text="Review this system", command=lambda: self.show("System")).pack(anchor="w")
        ttk.Button(home, text="Try JR OS", command=lambda: self.show("System")).pack(anchor="w")
        ttk.Label(home, text="Install to a new virtual disk image. Physical targets remain withheld.",
                  style="Muted.JR.TLabel").pack(anchor="w", pady=(0, 14))
        self.installer_button = ttk.Button(home, text="Install JR OS", command=self.install)
        self.installer_button.pack(anchor="w")

        android = self.page("Android", "Android")
        self.progress = ttk.Progressbar(android, mode='indeterminate', length=250)
        self.progress.pack(anchor='w', pady=(0, 8))
        controls = ttk.Frame(android, style="JR.TFrame")
        controls.pack(anchor="w", pady=(0, 10))
        self.start_button = self.android_button(controls, "Start", self.start, bool(profile))
        self.stop_button = self.android_button(controls, "Stop", self.stop)
        self.status_button = self.android_button(controls, "Check status", self.status)
        self.android_button(controls, "Requirements",
                            lambda: self.request("Checking requirements", android_requirements))
        if not self.linux:
            hint = "The Android runtime requires a Linux KVM host."
        elif not profile:
            hint = "Supply an Android guest profile to enable Start."
        elif not profile.serial:
            hint = "Open apps from the guest display."
        elif profile.runtime_script == "android_emulator.py":
            hint = "Development emulator backend; MT8189 operation is not qualified."
        else:
            hint = "App shortcuts use the configured local guest connection."
        ttk.Label(android, text=hint, style="Muted.JR.TLabel").pack(anchor="w", pady=(0, 8))
        if profile and profile.apps:
            self.apps = tk.Listbox(android, background=PANEL, foreground=TEXT,
                                   selectbackground="#375860", height=5)
            for label, _ in profile.apps:
                self.apps.insert("end", label)
            self.apps.pack(fill="x", pady=(0, 10))
            self.apps.bind("<Double-Button-1>", lambda event: self.launch_app())
            self.apps.bind("<Return>", lambda event: self.launch_app())
            buttons = ttk.Frame(android, style="JR.TFrame")
            buttons.pack(anchor="w")
            self.android_button(buttons, "Open selected app", self.launch_app, bool(profile.serial))

        system = self.page("System", "System")
        ttk.Label(system, textvariable=self.details, style="JR.TLabel",
                  justify="left").pack(anchor="w", pady=(0, 14))
        ttk.Button(system, text="Refresh", command=self.refresh).pack(anchor="w")
        ttk.Button(system, text="Desktop mode for next login", command=self.desktop_mode).pack(anchor="w")
        ttk.Button(system, text="JR setup & preferences", command=lambda:self.open_jr_app('first_setup.py')).pack(anchor="w")
        ttk.Button(system, text="JR App Center / manual updates", command=lambda:self.open_jr_app('app_center.py')).pack(anchor="w")
        ttk.Label(root, textvariable=self.message, padding=(26, 14),
                  style="Muted.JR.TLabel", wraplength=560).pack(fill="x")
        self.show("Home")

    def page(self, name, heading):
        page = ttk.Frame(self.body, style="JR.TFrame")
        ttk.Label(page, text=heading, style="Title.JR.TLabel").pack(anchor="w", pady=(0, 15))
        self.pages[name] = page
        return page

    def show(self, name):
        for page in self.pages.values():
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)
        if name == "System":
            self.refresh()

    def refresh(self):
        self.details.set(system_snapshot())

    def android_button(self, parent, text, command, configured=True):
        button = ttk.Button(parent, text=text, command=command)
        button.pack(side="left", padx=(0, 8))
        enabled = self.linux and configured
        if not enabled:
            button.state(["disabled"])
        self.buttons.append((button, enabled))
        return button

    def open_jr_app(self,name):
        try:
            path=Path(__file__).with_name(name)
            if not path.is_file():raise OSError('This image does not include '+name)
            subprocess.Popen(script_command(name))
        except OSError as error:
            self.message.set(f"Could not open JR application. {error}")

    def desktop_mode(self):
        try:
            subprocess.Popen(script_command('desktop_mode.py'))
        except OSError as error:
            self.message.set(f"Could not open desktop settings. {error}")

    def install(self):
        if os.environ.get("JR_INSTALLER_OUTPUT_ROOT", os.environ.get("JR_INSTALLER_VOLATILE_ROOT")) == "":
            self.message.set("This session has no temporary installer output directory.")
            return
        if self.installer and self.installer.poll() is None:
            self.message.set("The image installer is already open")
            return
        try:
            self.installer = subprocess.Popen(script_command("installer.py"))
            self.message.set("Image installer opened")
            process = self.installer
            self.root.after(700, lambda: self.monitor_installer(process))
        except OSError as error:
            self.message.set(f"Could not open installer. {error}")

    def monitor_installer(self, process):
        if process is not self.installer:
            return
        code = process.poll()
        if code is None:
            self.root.after(1000, lambda: self.monitor_installer(process))
        else:
            self.installer = None
            if code:
                self.message.set(f"Image installer exited with code {code}. See terminal output.")

    def start(self):
        if not self.linux or not self.profile or self.busy:
            return
        if self.guest and self.guest.poll() is None:
            self.message.set("Android launch is already active. Check status for details.")
            return
        try:
            self.guest_errors = tempfile.TemporaryFile(mode='w+b')
            self.guest = subprocess.Popen(
                runtime_command(self.runtime_dir, "start", *self.profile.start_args, profile=self.profile),
                stdin=subprocess.DEVNULL, stderr=self.guest_errors)
        except OSError as error:
            if self.guest_errors:
                self.guest_errors.close()
                self.guest_errors = None
            self.message.set(f"Could not start Android. {error}")
            return
        self.message.set("Android launch requested")
        self.guest_ready_reported = False
        self.progress.start(100)
        process = self.guest
        self.root.after(700, lambda: self.monitor_guest(process))

    def monitor_guest(self, process):
        if process is not self.guest:
            return
        code = process.poll()
        if code is None:
            if not self.busy and not self.guest_ready_reported:
                def check():
                    result = startup_status(self.runtime_dir, self.profile)
                    return result
                self.request('Checking Android startup', check)
            self.root.after(3000, lambda: self.monitor_guest(process))
            return
        self.progress.stop()
        self.guest = None
        error = ''
        if self.guest_errors:
            self.guest_errors.seek(0, 2)
            self.guest_errors.seek(max(0, self.guest_errors.tell()-1000))
            error = self.guest_errors.read().decode('utf-8', errors='replace').strip()
            self.guest_errors.close()
            self.guest_errors = None
        if code == 0:
            self.message.set("Android runtime exited")
        else:
            self.message.set(f"Android failed ({code}): {error or 'No diagnostic output; review the private runtime log.'}")

    def request(self, label, action):
        if self.busy or not self.linux:
            return
        self.busy = True
        for button, enabled in self.buttons:
            if enabled:
                button.state(["disabled"])
        self.message.set(label)

        def perform():
            try:
                self.results.put(action())
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                self.results.put(str(error))

        Thread(target=perform, daemon=True).start()
        self.root.after(70, self.finish)

    def finish(self):
        try:
            result = self.results.get_nowait()
        except Empty:
            self.root.after(70, self.finish)
            return
        self.message.set(result)
        if result.startswith('Android running') or result.startswith('Android VM running'):
            self.progress.stop()
            self.guest_ready_reported = True
        self.busy = False
        for button, enabled in self.buttons:
            if enabled:
                button.state(["!disabled"])

    def status(self):
        self.request("Checking Android status", lambda: f"Android VM {runtime_status(self.runtime_dir, self.profile)}")

    def stop(self):
        def action():
            call_runtime(self.runtime_dir, "stop", self.profile)
            return "Android stop requested"

        self.request("Requesting Android stop", action)

    def launch_app(self):
        if not self.profile or not self.profile.serial:
            return
        selected = self.apps.curselection()
        if not selected:
            self.message.set("Select an Android app")
            return
        label, component = self.profile.apps[selected[0]]

        def action():
            open_guest_app(self.runtime_dir, self.profile, component)
            return f"Android accepted the launch of {label}"

        self.request(f"Opening {label}", action)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android-profile", type=Path, help="optional JSON guest and app profile")
    parser.add_argument("--runtime-dir", type=Path, help="optional crosvm control directory")
    parser.add_argument("--page", choices=("Home", "Android", "System"), default="Home")
    parser.add_argument('--shell', action='store_true', help='full-screen JR desktop with Openbox')
    args = parser.parse_args()
    try:
        profile_path = args.android_profile or Path.home()/".config/jr-os-lite/android.json"
        profile = read_profile(profile_path.resolve()) if args.android_profile or profile_path.is_file() else None
        root = tk.Tk()
    except (OSError, ValueError, tk.TclError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    if args.shell:
        from shell import Shell
        desktop = Shell(root, profile, args.runtime_dir)
    else:
        desktop = Desktop(root, profile, args.runtime_dir)
        desktop.show(args.page)
    root.mainloop()


if __name__ == "__main__":
    main()
