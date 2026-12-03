"""Stage the JR package and its board dependency in a verified Skywalker checkout."""

from contextlib import contextmanager, ExitStack
from hashlib import sha256
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
COMPONENTS = ("desktop.py", "installer.py", "inspect_image.py", "android_runtime.py",
              "android_apps.py", "android_emulator.py", "build_metadata.py", "shell.py", "desktop_mode.py")
BSP = "chromeos-bsp-skywalker"
BSP_PIN = f"{BSP}-0.0.1-r69.ebuild"
BSP_JR = f"{BSP}-0.0.1-r69003.ebuild"
TK = b"dev-lang/python:3.11 tk\n"


@contextmanager
def stage_integration(checkout, evidence):
    overlay = checkout / "src/overlays/overlay-skywalker"
    packages = overlay / "chromeos-base"
    package = packages / "jr-os-lite"
    bsp = packages / BSP
    board_dependency = bsp / BSP_JR
    original_bsp = (bsp / BSP_PIN).read_bytes()
    token = b"\tchromeos-base/chromeos-bsp-baseboard-skywalker\n"
    if original_bsp.count(token) != 1:
        raise ValueError("pinned Skywalker BSP does not have the expected dependency list")

    use_file = overlay / "profiles/base/package.use"
    if use_file.is_dir():
        use_file /= "jr-os-lite"
    original_use = use_file.read_bytes() if use_file.is_file() else None
    if use_file.is_symlink():
        raise ValueError("unexpected symlink for the Skywalker package.use file")

    lock = checkout / ".repo/jr-os-lite-integration"
    lock.mkdir()
    with ExitStack() as cleanup:
        cleanup.callback(lock.rmdir)
        package.mkdir()
        cleanup.callback(shutil.rmtree, package)

        in_package = package / "files"
        in_package.mkdir()
        for name in COMPONENTS:
            shutil.copyfile(ROOT / "scripts" / name, in_package / name)
        for name in ("jr-session", "jr-desktop.conf"):
            shutil.copyfile(ROOT / "chromiumos" / name, in_package / name)
        shutil.copyfile(ROOT / "chromiumos/jr-os-lite-0.0.3.ebuild",
                        package / "jr-os-lite-0.0.3.ebuild")

        with board_dependency.open("xb") as ebuild:
            cleanup.callback(board_dependency.unlink)
            ebuild.write(original_bsp.replace(token, token + b"\tchromeos-base/jr-os-lite\n"))
        if original_use is None:
            with use_file.open("xb") as profile:
                cleanup.callback(use_file.unlink)
                profile.write(TK)
        else:
            with use_file.open("ab") as profile:
                cleanup.callback(use_file.write_bytes, original_use)
                profile.write(b"\n" + TK)
        staged = [board_dependency, use_file, *(p for p in package.rglob("*") if p.is_file())]
        hashes = {p.relative_to(overlay).as_posix(): sha256(p.read_bytes()).hexdigest()
                  for p in sorted(staged)}
        (evidence / "jr-overlay-sha256.json").write_text(
            json.dumps(hashes, indent=2) + "\n", encoding="utf-8")
        yield
