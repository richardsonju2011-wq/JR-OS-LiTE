#!/usr/bin/env python3
"""Build and inspect a pinned upstream ChromiumOS base image."""

import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shlex
import shutil
import subprocess
import sys
from uuid import uuid4
from xml.etree import ElementTree

from inspect_image import inspect_image
from chromiumos_integration import stage_integration

CONFIG = Path(__file__).resolve().parents[1] / "config" / "skywalker.json"
MIN_DISK_BYTES = 200_000_000_000
MIN_RAM_BYTES = 32_000_000_000
RAM_PER_PACKAGE_JOB = 4_000_000_000
CHROOT_CHECKOUT = PurePosixPath("/mnt/host/source")


def read_config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def build_commands(checkout, config, jobs, run_id, stage="image"):
    cros = str(checkout / "chromite/bin/cros")
    board_arg = f'--board={config["target"]["board"]}'
    profile = config["build_profile"]
    jobs_arg = f"--jobs={jobs}"
    run_dir = CHROOT_CHECKOUT / "src/build/jr-os-lite" / run_id
    packages = [cros, "build-packages", board_arg, f'--{profile["browser"]}', jobs_arg]
    if stage == "dependencies":
        return [packages + ["--pretend"]]
    if stage == "prebuilts":
        return [packages + ["--pretend", "--usepkgonly"]]
    if stage == "jr-package":
        return [packages + ["chromeos-base/jr-os-lite"]]
    return [
        packages,
        [cros, "build-image", board_arg, jobs_arg, profile["image"],
         f"--build-root={run_dir / 'compose'}", f"--output-root={run_dir / 'images'}"],
    ]


def host_resources(checkout):
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ValueError("build execution requires an x86_64 Linux ChromiumOS SDK host")
    meminfo = Path("/proc/meminfo").read_text(encoding="ascii")
    total, available = (
        int(re.search(rf"^{key}:\s+(\d+) kB$", meminfo, re.MULTILINE)[1]) * 1024
        for key in ("MemTotal", "MemAvailable")
    )
    return {
        "logical_cpus": len(os.sched_getaffinity(0)),
        "ram_bytes": total,
        "available_ram_bytes": available,
        "free_checkout_bytes": shutil.disk_usage(checkout).free,
        "platform": platform.platform(),
    }


def check_capacity(resources, jobs, full_image=True):
    if full_image and resources["ram_bytes"] < MIN_RAM_BYTES:
        raise ValueError("the builder needs at least 32 GB of effective RAM")
    if full_image and resources["free_checkout_bytes"] < MIN_DISK_BYTES:
        raise ValueError("the checkout filesystem needs at least 200 GB free")
    job_limit = min(resources["logical_cpus"],
                    resources["available_ram_bytes"] // RAM_PER_PACKAGE_JOB)
    if jobs > job_limit:
        raise ValueError(f"requested {jobs} package jobs, host preflight limit is {job_limit}")


def project_revisions(manifest, default_groups_only=False):
    root = ElementTree.fromstring(manifest)
    revisions = {}
    for project in root.findall("project"):
        if default_groups_only and "notdefault" in project.get("groups", "").split(","):
            continue
        name = project.attrib["name"]
        path = project.get("path", name)
        revision = project.get("revision", "")
        if path in revisions or not re.fullmatch("[0-9a-f]{40}", revision):
            raise ValueError(f"invalid, duplicate or unpinned manifest project: {path}")
        revisions[path] = (name, revision)
    if root.tag != "manifest" or not revisions:
        raise ValueError("manifest needs a nonempty set of pinned projects")
    return revisions


def capture(command, checkout):
    return subprocess.check_output(command, cwd=checkout)


def verify_checkout(checkout, config):
    overlay = checkout / "src/overlays" / f'overlay-{config["target"]["board"]}'
    metadata = checkout / ".repo"
    cros = checkout / "chromite/bin/cros"
    if not metadata.is_dir() or not overlay.is_dir():
        raise ValueError(f"expected a synced ChromiumOS checkout with {overlay}")
    if not cros.is_file() or not os.access(cros, os.X_OK):
        raise ValueError(f"expected an executable {cros}")
    if ((metadata / "local_manifest.xml").exists()
            or any((metadata / "local_manifests").glob("*.xml"))):
        raise ValueError("local manifests are outside the pinned public build profile")

    pin = config["upstream"]["revision"]
    manifests = metadata / "manifests"
    if capture(["git", "-C", str(manifests), "rev-parse", "HEAD"],
               checkout).decode("ascii").strip() != pin:
        raise ValueError(f"expected ChromiumOS manifest commit {pin}")
    manifest_name = config["upstream"]["manifest"]
    pinned = capture(["git", "-C", str(manifests), "show", f"{pin}:{manifest_name}"],
                     checkout)
    resolved = capture(["repo", "manifest", "-r"], checkout)
    expected = project_revisions(pinned, default_groups_only=True)
    actual = project_revisions(resolved)
    different = sorted(path for path in expected.keys() | actual.keys()
                       if expected.get(path) != actual.get(path))
    if different:
        raise ValueError(f"resolved projects differ from {manifest_name}: {', '.join(different)}")
    capture(["repo", "forall", "-e", "-c",
             'git diff --quiet HEAD -- && test -z "$(git ls-files --others --exclude-standard)"'],
            checkout)
    return resolved


def run_build(checkout, config, jobs, run_id, integrate=False, stage="image"):
    resources = host_resources(checkout)
    check_capacity(resources, jobs, full_image=(stage == "image"))
    resolved_manifest = verify_checkout(checkout, config)
    evidence = checkout / "src/build/jr-os-lite" / run_id
    evidence.mkdir(parents=True, exist_ok=False)
    (evidence / "manifest.xml").write_bytes(resolved_manifest)
    (evidence / "build.json").write_text(json.dumps({
        "config": config,
        "host": resources,
        "package_jobs": jobs,
        "jr_session_package": integrate,
        "stage": stage,
    }, indent=2) + "\n", encoding="utf-8")
    integration = stage_integration(checkout, evidence) if integrate else nullcontext()
    with integration:
        for command, filename in zip(build_commands(checkout, config, jobs, run_id, stage),
                                     ("packages.log", "image.log")):
            log = evidence / filename
            print(f"Running {shlex.join(command)}\nLog file {log}", flush=True)
            with log.open("xb") as output:
                subprocess.run(command, cwd=checkout, stdout=output,
                               stderr=subprocess.STDOUT, check=True)
    if stage != "image":
        print(f"Completed {stage} stage. See {evidence / 'packages.log'}")
        return

    board = config["target"]["board"]
    image_root = (evidence / "images" / board).resolve(strict=True)
    image_path = (image_root / "latest" / "chromiumos_base_image.bin").resolve(strict=True)
    if not image_root.is_relative_to(evidence) or not image_path.is_relative_to(image_root):
        raise ValueError("generated image path resolves outside this build")
    report = inspect_image(image_path)
    report["image"] = image_path.relative_to(evidence).as_posix()
    report_path = evidence / "image.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (evidence / "SHA256SUMS").write_text(
        f"{report['sha256']}  {report['image']}\n", encoding="ascii")
    print(f"Inspected image {image_path}\nImage report {report_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path.cwd(),
                        help="root of the pinned public ChromiumOS checkout")
    parser.add_argument("--jobs", type=int, default=1,
                        help="upstream job limit (default: 1)")
    parser.add_argument("--execute", action="store_true",
                        help="run the build on an x86_64 Linux SDK host")
    parser.add_argument("--integrate-jr", action="store_true",
                        help="include the JR session package")
    parser.add_argument("--stage", choices=("image", "dependencies", "prebuilts", "jr-package"),
                        default="image", help="run a dependency, package, or image stage")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be a positive integer")
    if args.stage == "prebuilts" and args.integrate_jr:
        parser.error("check upstream prebuilts before adding the local JR package")
    integrate = args.integrate_jr or args.stage == "jr-package"
    checkout = args.checkout.resolve()
    config = read_config()
    run_id = uuid4().hex if args.execute else "RUN_ID"
    print(f"Host build directory: {checkout}", flush=True)
    print(f'Public manifest commit: {config["upstream"]["revision"]}', flush=True)
    if integrate:
        print("Skywalker BSP will include the JR desktop package", flush=True)
    if not args.execute:
        for command in build_commands(checkout, config, args.jobs, run_id, args.stage):
            print(shlex.join(command))
        return
    try:
        run_build(checkout, config, args.jobs, run_id, integrate, args.stage)
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Upstream command failed ({exc.returncode}): "
                    f"{shlex.join(exc.cmd)}\n")
    except (OSError, ValueError, ElementTree.ParseError) as exc:
        parser.exit(1, f"Build could not complete: {exc}\n")


if __name__ == "__main__":
    main()
