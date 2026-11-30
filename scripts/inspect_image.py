#!/usr/bin/env python3
"""Report the GPT layout and SHA-256 of a raw ChromiumOS image file."""

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
from uuid import UUID
from zlib import crc32


SECTOR_SIZE = 512
GPT_HEADER = struct.Struct("<8sIIIIQQQQ16sQIII")
PARTITION_RANGE = struct.Struct("<16s16sQQ")
MIN_TABLE_SIZE = 16 * 1024
MAX_TABLE_SIZE = 1024 * 1024
EMPTY_GUID = bytes(16)
SLOT_A = {
    2: ("KERN-A", UUID("fe3a2a5d-4f32-41a7-b725-accc3285a309")),
    3: ("ROOT-A", UUID("3cb8e202-3b7e-47dd-8a3c-7ff2a13cfcec")),
}


@dataclass(frozen=True)
class Gpt:
    first_usable: int
    last_usable: int
    disk_guid: bytes
    entry_size: int
    entries: bytes


def read_at(stream, offset, length):
    stream.seek(offset)
    data = stream.read(length)
    if len(data) != length:
        raise ValueError("image ended during inspection")
    return data


def read_gpt(stream, header_lba, last_lba):
    primary = header_lba == 1
    label = "primary" if primary else "backup"
    header = read_at(stream, header_lba * SECTOR_SIZE, SECTOR_SIZE)
    (signature, revision, header_size, header_crc, reserved, current, alternate,
     first, last, guid, entries_lba, entry_count, entry_size, entries_crc) = (
        GPT_HEADER.unpack_from(header)
    )
    if (signature != b"EFI PART" or revision != 0x10000
            or header_size != GPT_HEADER.size or reserved):
        raise ValueError(f"invalid {label} GPT header format")
    header_for_crc = bytearray(header[:header_size])
    struct.pack_into("<I", header_for_crc, 16, 0)
    if crc32(header_for_crc) != header_crc:
        raise ValueError(f"invalid {label} GPT header CRC")
    expected_alternate = last_lba if primary else 1
    if (current != header_lba or alternate != expected_alternate
            or not 1 < first <= last < last_lba or guid == EMPTY_GUID):
        raise ValueError(f"invalid {label} GPT header fields")

    table_size = entry_count * entry_size
    if (entry_size < 128 or entry_size & (entry_size - 1)
            or not MIN_TABLE_SIZE <= table_size <= MAX_TABLE_SIZE):
        raise ValueError(f"invalid {label} GPT partition entry dimensions")
    table_sectors = (table_size + SECTOR_SIZE - 1) // SECTOR_SIZE
    table_end = entries_lba + table_sectors - 1
    if primary:
        in_bounds = current < entries_lba <= table_end < first
    else:
        in_bounds = last < entries_lba <= table_end < current
    if not in_bounds:
        raise ValueError(f"{label} GPT partition entries are out of bounds")
    entries = read_at(stream, entries_lba * SECTOR_SIZE, table_size)
    if crc32(entries) != entries_crc:
        raise ValueError(f"invalid {label} GPT partition entry CRC")

    return Gpt(first, last, guid, entry_size, entries)


def inspect_partitions(gpt):
    ranges = []
    guids = set()
    partitions = []
    for number, offset in enumerate(range(0, len(gpt.entries), gpt.entry_size), 1):
        type_guid, guid, first, last = PARTITION_RANGE.unpack_from(gpt.entries, offset)
        if type_guid == EMPTY_GUID:
            continue
        if guid == EMPTY_GUID or guid in guids:
            raise ValueError(f"invalid or duplicate GUID in partition {number}")
        if not gpt.first_usable <= first <= last <= gpt.last_usable:
            raise ValueError(f"partition {number} is outside the usable GPT range")
        guids.add(guid)
        ranges.append((first, last))

        if number in SLOT_A:
            expected_name, expected_type = SLOT_A[number]
            name_bytes = gpt.entries[offset + 56:offset + 128]
            name = name_bytes.decode("utf-16-le").split("\0", 1)[0]
            if name != expected_name or type_guid != expected_type.bytes_le:
                raise ValueError(f"partition {number} must be ChromeOS {expected_name}")
            size = (last - first + 1) * SECTOR_SIZE
            if number == 2 and size <= 64 * 1024:
                raise ValueError("KERN-A has no space beyond the signature header")
            partitions.append({
                "number": number,
                "name": name,
                "type_guid": str(expected_type),
                "first_lba": first,
                "last_lba": last,
                "size_bytes": size,
            })

    ranges.sort()
    if any(left[1] >= right[0] for left, right in zip(ranges, ranges[1:])):
        raise ValueError("GPT partitions overlap")
    if len(partitions) != len(SLOT_A):
        raise ValueError("expected ChromeOS KERN-A and ROOT-A in partitions 2 and 3")
    return partitions


def file_sha256(stream, size, progress=None):
    stream.seek(0)
    digest = hashlib.sha256()
    remaining = size
    if progress is not None:
        progress(0, size)
    while remaining:
        chunk = stream.read(min(remaining, 1024 * 1024))
        if not chunk:
            raise ValueError("image ended during hashing")
        digest.update(chunk)
        remaining -= len(chunk)
        if progress is not None:
            progress(size - remaining, size)
    return digest.hexdigest()


def open_image_read_only(path, flags):
    # Keep replaced symlinks and FIFOs from redirecting or blocking an open on POSIX.
    return os.open(path, flags | getattr(os, "O_NOFOLLOW", 0)
                   | getattr(os, "O_NONBLOCK", 0))


def inspect_image(path, *, progress=None):
    if os.name == "nt" and path.drive.startswith(("\\\\.\\", "\\\\?\\")):
        raise ValueError("expected a regular image file")
    initial = path.lstat()
    if not stat.S_ISREG(initial.st_mode):
        raise ValueError("expected a regular image file")
    with open(path, "rb", opener=open_image_read_only) as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or not os.path.samestat(initial, before):
            raise ValueError("image path changed while opening")
        size = before.st_size
        if size <= 2 * SECTOR_SIZE or size % SECTOR_SIZE:
            raise ValueError("expected a raw image with complete 512-byte sectors")

        last_lba = size // SECTOR_SIZE - 1
        primary = read_gpt(stream, 1, last_lba)
        backup = read_gpt(stream, last_lba, last_lba)
        if primary != backup:
            raise ValueError("primary and backup GPT disagree")
        partitions = inspect_partitions(primary)
        sha256 = file_sha256(stream, size, progress)
        after = os.fstat(stream.fileno())
        if (after.st_size, after.st_mtime_ns, after.st_ctime_ns) != (
            size, before.st_mtime_ns, before.st_ctime_ns
        ):
            raise ValueError("image changed during inspection")

    return {
        "inspection": "gpt-layout-and-sha256",
        "size_bytes": size,
        "sha256": sha256,
        "sector_size": SECTOR_SIZE,
        "disk_guid": str(UUID(bytes_le=primary.disk_guid)),
        "partitions": partitions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="path to a regular raw disk image file")
    args = parser.parse_args()
    try:
        report = inspect_image(args.image)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
