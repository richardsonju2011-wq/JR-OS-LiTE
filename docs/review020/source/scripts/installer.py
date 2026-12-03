#!/usr/bin/env python3
"""Create a checksum-checked raw image copy as a new regular file."""

import argparse
import json
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import re
import shutil
import stat
import tempfile
from threading import Event, Thread
from time import monotonic

from inspect_image import SECTOR_SIZE, inspect_image, open_image_read_only


COPY_CHUNK_SIZE = 1024 * 1024
IMAGE_EXTENSIONS = {".bin", ".img"}
VOLATILE_IMAGE_LIMIT = 64 * 1024 * 1024


class InstallCancelled(Exception):
    """The user cancelled before publishing the image."""


def local_absolute_path(path):
    if os.name == "nt":
        if path.drive.startswith("\\\\") or (path.drive and not path.is_absolute()):
            raise ValueError("choose a path on a local drive")
        for part in path.parts[int(bool(path.anchor)):]:
            if hasattr(os.path, "isreserved"):
                reserved = os.path.isreserved(part)
            else:
                reserved = Path(part).is_reserved() or ":" in part
            if reserved:
                raise ValueError("choose an ordinary file path")
    return Path(os.path.abspath(path))


def checked_directory(directory):
    for part in (*reversed(directory.parents), directory):
        info = part.lstat()
        if (not stat.S_ISDIR(info.st_mode)
                or getattr(info, "st_file_attributes", 0)
                & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
            raise ValueError("choose folders without symbolic links or junctions")
    return info


def sync_parent(directory):
    if os.name == "nt":
        return
    descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


class TransferMeter:
    """Phase-local measured throughput; no image-sized allocations."""

    def __init__(self, clock=monotonic):
        self.clock = clock
        self.phase = None

    def describe(self, phase, done, total):
        now = self.clock()
        if phase != self.phase:
            self.phase, self.started, self.initial = phase, now, done
        elapsed = now - self.started
        speed = (done - self.initial) / elapsed if elapsed > 0 else 0
        remaining = max(0, total - done) / speed if speed > 0 else None
        eta = f"{remaining:.0f} s remaining" if remaining is not None else "estimating time"
        return f"{phase}: {100 * done / total:.1f}% | {speed / 1048576:.1f} MiB/s | {eta}"


def install_image(source: Path, destination: Path, expected_sha256: str, *,
                  progress=None, cancelled=None, output_root=None, volatile=False):
    """Validate GPT and checksum before atomically publishing a new image file."""
    checksum = expected_sha256.strip().lower()
    if not re.fullmatch("[0-9a-f]{64}", checksum):
        raise ValueError("enter the expected 64-digit SHA-256")
    source = local_absolute_path(source)
    destination = local_absolute_path(destination)
    if output_root is not None and destination.parent != local_absolute_path(output_root):
        raise ValueError(f"choose a new file directly in {output_root}")
    if destination.suffix.lower() not in IMAGE_EXTENSIONS:
        raise ValueError("name the new image file with a .img or .bin extension")

    def update(phase, done, total):
        if cancelled is not None and cancelled():
            raise InstallCancelled("Cancelled. No image file was created.")
        if progress is not None:
            progress(phase, done, total)

    checked_directory(source.parent)
    parent_info = checked_directory(destination.parent)
    if os.path.lexists(destination):
        raise FileExistsError("the destination already exists")
    source_info = source.lstat()
    if (not stat.S_ISREG(source_info.st_mode)
            or getattr(source_info, "st_file_attributes", 0)
            & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
        raise ValueError("choose a regular source image file")
    size = source_info.st_size
    if volatile and size > VOLATILE_IMAGE_LIMIT:
        raise ValueError("this session's temporary installer accepts images up to 64 MiB")
    if size <= 2 * SECTOR_SIZE or size % SECTOR_SIZE:
        raise ValueError("source must contain a raw image with complete 512-byte sectors")
    if shutil.disk_usage(destination.parent).free < size:
        raise OSError(f"the destination needs at least {size:,} bytes of free space")

    update("Copying image", 0, size)
    with tempfile.TemporaryDirectory(prefix=".jr-install-", dir=destination.parent) as staging:
        probe = Path(staging) / "link-probe"
        linked = Path(staging) / "link-probe-linked"
        try:
            probe.write_bytes(b"JR publication preflight\n")
            os.link(probe, linked)
        except OSError as exc:
            raise OSError("The destination cannot publish images with hard links. "
                          "Check folder permissions or choose a filesystem with hard-link support, such as ext4 or NTFS; "
                          "FAT and exFAT are unsupported.") from exc
        finally:
            linked.unlink(missing_ok=True)
            probe.unlink(missing_ok=True)
        staged = Path(staging) / "image"
        with open(source, "rb", opener=open_image_read_only) as input_stream:
            opened = os.fstat(input_stream.fileno())
            if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(source_info, opened):
                raise ValueError("source path changed while opening")
            if opened.st_size != size:
                raise ValueError("source image changed before copying")
            with staged.open("xb") as output_stream:
                copied = 0
                while copied < size:
                    block = input_stream.read(min(COPY_CHUNK_SIZE, size - copied))
                    if not block:
                        raise ValueError("source image ended during copying")
                    output_stream.write(block)
                    copied += len(block)
                    update("Copying image", copied, size)
                output_stream.flush()
                os.fsync(output_stream.fileno())
            after = os.fstat(input_stream.fileno())
            if (after.st_size, after.st_mtime_ns, after.st_ctime_ns) != (
                    size, opened.st_mtime_ns, opened.st_ctime_ns):
                raise ValueError("source image changed during copying")

        report = inspect_image(staged, progress=lambda done, total:
                               update("Checking GPT and SHA-256", done, total))
        if report["sha256"] != checksum:
            raise ValueError("image SHA-256 does not match the expected checksum")
        update("Publishing image", 0, 1)
        if not os.path.samestat(parent_info, checked_directory(destination.parent)):
            raise ValueError("destination folder changed during installation")

        # Hard-link publication is atomic and fails if any destination already exists.
        # The staging directory and final file are on the same filesystem.
        os.link(staged, destination)
        try:
            sync_parent(destination.parent)
        except OSError as exc:
            raise OSError(f"Verified copy created at {destination}. "
                          f"Could not sync its directory: {exc}") from exc

    report["destination"] = str(destination)
    return report


def launch_installer(source="", destination="", sha256="", *, output_root=None, volatile=False):
    import tkinter as tk
    from tkinter import filedialog, ttk

    window = tk.Tk()
    window.title("JR OS Lite Installer")
    window.configure(background='#101923')
    style = ttk.Style(window)
    style.theme_use('clam')
    style.configure('.', background='#101923', foreground='#e6f2f4')
    style.configure('TButton', padding=(12, 8), background='#1c2b38', foreground='#61ddca')
    style.configure('TEntry', fieldbackground='#1c2b38', foreground='#e6f2f4', insertcolor='#61ddca')
    style.configure('Horizontal.TProgressbar', background='#61ddca', troughcolor='#1c2b38')
    window.resizable(True, False)
    form = ttk.Frame(window, padding=24)
    form.pack(fill="both", expand=True)
    form.columnconfigure(0, weight=1)

    ttk.Label(form, text="Install JR OS  /  Virtual disk",
              font=("TkDefaultFont", 17, "bold")).grid(columnspan=2, sticky="w")
    ttk.Label(
        form,
        text="Use a SHA-256 from a trusted source. The installer checks the GPT "
             "layout and checksum. Device boot compatibility needs a separate test.",
        wraplength=485, justify="left",
    ).grid(row=1, columnspan=2, sticky="w", pady=(6, 18))

    source_value = tk.StringVar(value=source)
    destination_value = tk.StringVar(value=destination)
    checksum_value = tk.StringVar(value=sha256)
    filetypes = [("Raw disk images", ("*.bin", "*.img")), ("All files", "*")]

    def browse(value, chooser, **options):
        chosen = chooser(parent=window, filetypes=filetypes, **options)
        if chosen:
            value.set(chosen)

    fields = []
    for row, label, value, choose in (
        (2, "Source image", source_value,
         lambda: browse(source_value, filedialog.askopenfilename)),
        (4, "New image file", destination_value,
         lambda: browse(destination_value, filedialog.asksaveasfilename,
                        initialdir=output_root, defaultextension=".img", confirmoverwrite=False)),
        (6, "Expected SHA-256", checksum_value, None),
    ):
        ttk.Label(form, text=label).grid(row=row, sticky="w")
        entry = ttk.Entry(form, textvariable=value, width=60)
        entry.grid(row=row + 1, sticky="ew", pady=(4, 12), columnspan=1 if choose else 2)
        fields.append(entry)
        if choose:
            button = ttk.Button(form, text="Browse", command=choose)
            button.grid(row=row + 1, column=1, padx=(8, 0), pady=(4, 12))
            fields.append(button)

    status = tk.StringVar(value="Choose a source image and a new file destination.")
    ttk.Label(form, textvariable=status, wraplength=485,
              justify="left").grid(row=8, columnspan=2, sticky="w", pady=(4, 8))
    bar = ttk.Progressbar(form, maximum=100)
    bar.grid(row=9, columnspan=2, sticky="ew")
    actions = ttk.Frame(form)
    actions.grid(row=10, columnspan=2, sticky="e", pady=(16, 0))

    messages = SimpleQueue()
    stop = Event()
    worker = None
    closing = False
    reviewed = None
    meter = TransferMeter()

    def request_cancel():
        stop.set()
        status.set("Cancelling…")
        cancel_button.state(["disabled"])

    def request_close():
        nonlocal closing
        if worker is None:
            window.destroy()
        else:
            closing = True
            request_cancel()

    def poll():
        nonlocal worker
        try:
            while True:
                kind, payload = messages.get_nowait()
                if kind == "progress":
                    if not stop.is_set():
                        phase, done, total = payload
                        status.set(meter.describe(phase, done, total))
                        bar["value"] = 100 * done / total
                    continue

                worker = None
                if closing:
                    window.destroy()
                    return
                for field in fields:
                    field.state(["!disabled"])
                start_button.state(["!disabled"])
                cancel_button.state(["disabled"])
                if kind == "success":
                    bar["value"] = 100
                    status.set(f"Created {payload['destination']}. GPT and SHA-256 matched.")
                else:
                    bar["value"] = 0
                    status.set(payload)
                return
        except Empty:
            window.after(60, poll)

    def start():
        nonlocal worker
        if not source_value.get().strip() or not destination_value.get().strip():
            status.set("Choose both the source image and the new image file.")
            return
        selected = (Path(source_value.get().strip()), Path(destination_value.get().strip()),
                    checksum_value.get())
        if selected != reviewed:
            status.set("Review the current source, destination and checksum before copying.")
            return
        stop.clear()
        bar["value"] = 0
        status.set("Preparing image…")
        for field in fields:
            field.state(["disabled"])
        start_button.state(["disabled"])
        cancel_button.state(["!disabled"])

        def run():
            previous_phase = None
            last_update = 0.0

            def report(phase, done, total):
                nonlocal previous_phase, last_update
                now = monotonic()
                if previous_phase != phase or done == total or now - last_update >= 0.1:
                    messages.put(("progress", (phase, done, total)))
                    previous_phase = phase
                    last_update = now

            try:
                outcome = install_image(*selected, progress=report, cancelled=stop.is_set,
                                        output_root=output_root, volatile=volatile)
            except (OSError, ValueError, InstallCancelled) as exc:
                messages.put(("error", str(exc)))
            else:
                messages.put(("success", outcome))

        worker = Thread(target=run, name="jr-image-installer")
        worker.start()
        window.after(60, poll)

    cancel_button = ttk.Button(actions, text="Cancel", command=request_cancel)
    cancel_button.pack(side="left", padx=(0, 8))
    cancel_button.state(["disabled"])
    def review_selection():
        nonlocal reviewed
        selected = (Path(source_value.get().strip()), Path(destination_value.get().strip()),
                    checksum_value.get())
        if (not source_value.get().strip() or not destination_value.get().strip()
                or not re.fullmatch("[0-9a-fA-F]{64}", selected[2].strip())):
            status.set("Choose both files and enter a 64-digit SHA-256 to review.")
            return
        reviewed = selected
        status.set(f"Source: {selected[0]}\nNew file: {selected[1]}\n"
                   f"SHA-256: {selected[2].strip()}\n"
                   "A verified copy will be created. This does not install to a device.")

    review_button = ttk.Button(actions, text="Review selection", command=review_selection)
    review_button.pack(side="left", padx=(0, 8))
    fields.append(review_button)
    start_button = ttk.Button(actions, text="Create image file", command=start)
    start_button.pack(side="left")
    window.protocol("WM_DELETE_WINDOW", request_close)
    window.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--sha256", help="expected checksum from a trusted source")
    parser.add_argument("--headless", action="store_true",
                        help="create an image file without opening the graphical installer")
    args = parser.parse_args()
    output = os.environ.get("JR_INSTALLER_OUTPUT_ROOT",
                            os.environ.get("JR_INSTALLER_VOLATILE_ROOT"))
    if output == "":
        parser.exit(1, "No temporary output directory is available in this session.\n")
    output_root = Path(output) if output else None
    volatile = ("JR_INSTALLER_VOLATILE_ROOT" in os.environ
                and "JR_INSTALLER_OUTPUT_ROOT" not in os.environ)
    if not args.headless:
        launch_installer(str(args.source or ""), str(args.destination or ""), args.sha256 or "",
                         output_root=output_root, volatile=volatile)
        return
    if args.source is None or args.destination is None or args.sha256 is None:
        parser.error("--headless requires --source, --destination and --sha256")
    try:
        report = install_image(args.source, args.destination, args.sha256, output_root=output_root,
                               volatile=volatile)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    except KeyboardInterrupt:
        parser.exit(130, f"{parser.prog}: interrupted\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
