#!/usr/bin/env python3
"""Compare rootfs archive contents without unpacking them."""

import argparse
import hashlib
import json
import tarfile


def inventory(path):
    contents = {}
    with tarfile.open(path) as archive:
        for member in archive:
            digest = None
            if member.isfile():
                stream = archive.extractfile(member)
                hasher = hashlib.sha256()
                while block := stream.read(1024 * 1024):
                    hasher.update(block)
                digest = hasher.hexdigest()
            contents[member.name] = (member.mode, member.uid, member.gid, member.mtime,
                                     member.type.decode("ascii"), member.linkname, digest)
    return contents


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first")
    parser.add_argument("second")
    args = parser.parse_args()
    first, second = inventory(args.first), inventory(args.second)
    changes = sorted(name for name in first.keys() | second.keys()
                     if first.get(name) != second.get(name))
    print(json.dumps({"different_members": changes}, indent=2))


if __name__ == "__main__":
    main()
