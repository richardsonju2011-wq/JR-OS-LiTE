#!/usr/bin/env python3
"""Record official AOSP SDK image bytes and provenance, never redistribute them."""
import hashlib
import json
import os
from pathlib import Path

sdk = Path(os.environ['ANDROID_HOME'])
root = sdk/'system-images/android-35/default/x86_64'
properties = (root/'source.properties').read_text()
if 'SystemImage.TagId=default' not in properties:
    raise ValueError('Require the default AOSP image, not Google APIs or Play images')
files = {}
for path in sorted(root.iterdir()):
    if path.is_file():
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            while block := stream.read(1048576): digest.update(block)
        files[path.name] = {'size_bytes':path.stat().st_size,'sha256':digest.hexdigest()}
out = Path(os.environ['JR_ANDROID_OUT'])
(out/'image-inventory.json').write_text(json.dumps({
    'package':'system-images;android-35;default;x86_64',
    'official_repository':'https://dl.google.com/android/repository/sys-img/android/sys-img2-3.xml',
    'source_properties':properties,'files':files,'binaries_redistributed':False,
    'host_distribution':'Official Android SDK packages under their supplied licenses; AOSP default guest, no GApps'},indent=2)+'\n')
