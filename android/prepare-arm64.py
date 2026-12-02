#!/usr/bin/env python3
"""Prepare a pinned official development AOSP ARM64 SDK guest, not a Cuttlefish disk.

No production guest or target compatibility claim. Run only in a disposable
workspace after accepting the SDK's distribution terms. Never opens devices.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request
import zipfile

URL = 'https://dl.google.com/android/repository/sys-img/android/arm64-v8a-35_r02.zip'
SIZE = 769099654
SHA1 = '2026a06409db630b56711afdbffb457c1dbaed49'
SHA256 = '1e6ae4fca6449c07278a333311f0ef29c5101d1e3e18ba48fbe9bd2dc5006926'
SELECTED = {'kernel-ranchu', 'ramdisk.img', 'system.img', 'vendor.img', 'userdata.img',
            'source.properties', 'NOTICE.txt', 'advancedFeatures.ini'}


def extract(archive, output):
    seen = set()
    total = 0
    with zipfile.ZipFile(archive) as source:
        for item in source.infolist():
            name = item.filename.rsplit('/', 1)[-1]
            if name not in SELECTED:
                continue
            total += item.file_size
            if name in seen or total > 6*1024**3:
                raise ValueError('Duplicate or oversized guest archive entry')
            seen.add(name)
            with source.open(item) as stream, (output/name).open('xb') as target:
                shutil.copyfileobj(stream, target, 1024*1024)
    if not {'kernel-ranchu', 'ramdisk.img', 'system.img', 'source.properties'} <= seen:
        raise ValueError('Incomplete official guest')


def prepare(output):
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    if shutil.disk_usage(output).free < 10*1024**3:
        raise ValueError('Preparation requires 10 GiB free disposable workspace')
    archive = output/'download.zip'
    sha1, sha256, size = hashlib.sha1(), hashlib.sha256(), 0
    with urllib.request.urlopen(URL, timeout=60) as response, archive.open('xb') as target:
        while block := response.read(1024*1024):
            size += len(block)
            if size > SIZE:
                raise ValueError('Download exceeds pinned size')
            target.write(block); sha1.update(block); sha256.update(block)
    if size != SIZE or sha1.hexdigest() != SHA1 or sha256.hexdigest() != SHA256:
        raise ValueError('Official repository size/checksum mismatch')
    extract(archive, output)
    properties = (output/'source.properties').read_text()
    if 'SystemImage.Abi=arm64-v8a' not in properties or 'SystemImage.TagId=default' not in properties:
        raise ValueError('Require AOSP default ARM64 guest')
    files = {}
    for path in sorted(output.iterdir()):
        if path == archive:
            continue
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            while block := stream.read(1024*1024): digest.update(block)
        files[path.name] = {'size': path.stat().st_size, 'sha256': digest.hexdigest()}
    report = {'url':URL, 'archive_size':size, 'repository_sha1':SHA1,
              'archive_sha256':sha256.hexdigest(), 'files':files,
              'source_properties':properties, 'guest_kind':'SDK ranchu, NOT Cuttlefish',
              'production_qualified':False, 'binaries_redistributed':False}
    (output.parent/'arm64-guest-inventory.json').write_text(json.dumps(report, indent=2)+'\n')
    archive.unlink()  # Only the verified disposable download, never a device.


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    prepare(parser.parse_args().output)
