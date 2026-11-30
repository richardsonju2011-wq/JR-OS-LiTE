#!/usr/bin/env python3
"""Plan or run a host-side upstream ChromiumOS build."""

import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess

CONFIG = Path(__file__).resolve().parents[1] / "config" / "skywalker.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path.cwd(),
                        help="root of a synced public ChromiumOS checkout")
    parser.add_argument("--execute", action="store_true",
                        help="run the printed commands on the build host")
    args = parser.parse_args()

    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    board = config["target"]["board"]
    profile = config["build_profile"]
    checkout = args.checkout.resolve()
    chromite = checkout / "chromite" / "bin"
    board_arg = f"--board={board}"
    commands = [
        [str(chromite / "cros"), "build-packages", board_arg,
         f'--{profile["browser"]}'],
        [str(chromite / "cros"), "build-image", board_arg,
         profile["image"]],
    ]

    print(f"Host build directory: {checkout}", flush=True)
    for command in commands:
        print(shlex.join(command), flush=True)
    if not args.execute:
        return

    overlay = checkout / "src" / "overlays" / f"overlay-{board}"
    if not (checkout / ".repo").is_dir() or not overlay.is_dir():
        parser.error(f"expected a synced ChromiumOS checkout with {overlay}")
    if not (chromite / "cros").is_file() or not os.access(chromite / "cros", os.X_OK):
        parser.error(f"expected an executable {chromite / 'cros'}")

    for command in commands:
        try:
            subprocess.run(command, cwd=checkout, check=True)
        except subprocess.CalledProcessError as exc:
            parser.exit(1, f"Upstream command failed ({exc.returncode}): "
                        f"{shlex.join(command)}\n")
        except OSError as exc:
            parser.exit(1, f"Could not run upstream command: {exc}\n")


if __name__ == "__main__":
    main()
