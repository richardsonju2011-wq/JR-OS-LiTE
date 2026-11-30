#!/usr/bin/env python3
"""Exercise raw-image inspection using synthetic GPT files."""

import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from uuid import UUID
from zlib import crc32

from inspect_image import inspect_image


SECTOR = 512
LAST_LBA = 3071
DISK_GUID = UUID("9d772642-fa97-42fa-bf75-cc2c5d957830")
KERNEL_TYPE = UUID("fe3a2a5d-4f32-41a7-b725-accc3285a309")
ROOT_TYPE = UUID("3cb8e202-3b7e-47dd-8a3c-7ff2a13cfcec")
BACKUP_TABLE_LBA = LAST_LBA - 32


def table(first_root_lba=256, root_type=ROOT_TYPE, kernel_end=191):
    entries = bytearray(128 * 128)
    for number, name, kind, first, last in (
        (2, "KERN-A", KERNEL_TYPE, 34, kernel_end),
        (3, "ROOT-A", root_type, first_root_lba, 2303),
    ):
        struct.pack_into(
            "<16s16sQQQ72s", entries, (number - 1) * 128,
            kind.bytes_le, UUID(int=number).bytes_le, first, last, 0,
            name.encode("utf-16-le"),
        )
    return entries


def raw_image(entries=None, backup_entries=None, primary_count=128):
    if entries is None:
        entries = table()
    if backup_entries is None:
        backup_entries = entries
    image = bytearray((LAST_LBA + 1) * SECTOR)
    # Protective MBR is present even though the inspector focuses on GPT.
    struct.pack_into("<B3xB3xII", image, 446, 0, 0xEE, 1, LAST_LBA)
    image[510:512] = b"\x55\xaa"
    for current, alternate, table_lba, copy, count in (
        (1, LAST_LBA, 2, entries, primary_count),
        (LAST_LBA, 1, BACKUP_TABLE_LBA, backup_entries, 128),
    ):
        header = struct.pack(
            "<8sIIIIQQQQ16sQIII", b"EFI PART", 0x10000, 92, 0, 0, current,
            alternate, 34, BACKUP_TABLE_LBA - 1, DISK_GUID.bytes_le, table_lba,
            count, 128, crc32(copy),
        )
        offset = current * SECTOR
        image[offset:offset + len(header)] = header
        struct.pack_into("<I", image, offset + 16, crc32(header))
        start = table_lba * SECTOR
        image[start:start + len(copy)] = copy
    return image


class ImageInspectionTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.image = Path(workspace.name) / "image with spaces.bin"

    def cli(self):
        return subprocess.run(
            [sys.executable, "-B", str(Path(__file__).with_name("inspect_image.py")),
             str(self.image)],
            capture_output=True, text=True,
        )

    def test_valid_layout_and_whole_image_sha256(self):
        image = raw_image()
        image[2200 * SECTOR] = 243
        self.image.write_bytes(image)

        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["sha256"], hashlib.sha256(image).hexdigest())
        self.assertEqual(report["size_bytes"], len(image))
        self.assertEqual(report["disk_guid"], str(DISK_GUID))
        self.assertEqual(
            [(part["number"], part["name"], part["type_guid"], part["size_bytes"])
             for part in report["partitions"]],
            [(2, "KERN-A", str(KERNEL_TYPE), 158 * SECTOR),
             (3, "ROOT-A", str(ROOT_TYPE), 2048 * SECTOR)],
        )
        self.assertEqual(self.image.read_bytes(), image)

    def test_rejects_each_invalid_gpt_crc(self):
        for label, lba, field_offset in (
            ("primary GPT header", 1, 16),
            ("backup GPT header", LAST_LBA, 16),
            ("primary GPT partition entry", 2, 128 + 56),
            ("backup GPT partition entry", BACKUP_TABLE_LBA, 128 + 56),
        ):
            with self.subTest(label=label):
                image = raw_image()
                image[lba * SECTOR + field_offset] ^= 1
                self.image.write_bytes(image)
                with self.assertRaisesRegex(ValueError, f"invalid {label} CRC"):
                    inspect_image(self.image)

    def test_rejects_disagreement_between_valid_copies(self):
        self.image.write_bytes(raw_image(backup_entries=table(first_root_lba=257)))
        with self.assertRaisesRegex(ValueError, "primary and backup GPT disagree"):
            inspect_image(self.image)

    def test_rejects_invalid_partition_ranges_and_sizes(self):
        for entries, reason in (
            (table(first_root_lba=33), "outside the usable GPT range"),
            (table(first_root_lba=192, kernel_end=192), "GPT partitions overlap"),
            (table(kernel_end=34), "no space beyond the signature header"),
        ):
            with self.subTest(reason=reason):
                self.image.write_bytes(raw_image(entries=entries))
                with self.assertRaisesRegex(ValueError, reason):
                    inspect_image(self.image)

    def test_rejects_incorrect_type_and_number(self):
        wrong_type = table(root_type=UUID(int=1))
        wrong_slot = table()
        wrong_slot[384:512] = wrong_slot[256:384]
        wrong_slot[256:384] = bytes(128)
        for entries, reason in (
            (wrong_type, "partition 3 must be ChromeOS ROOT-A"),
            (wrong_slot, "KERN-A and ROOT-A in partitions 2 and 3"),
        ):
            with self.subTest(reason=reason):
                self.image.write_bytes(raw_image(entries=entries))
                result = self.cli()
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(reason, result.stderr)

    def test_rejects_oversized_table(self):
        self.image.write_bytes(raw_image(primary_count=0xffffffff))
        with self.assertRaisesRegex(ValueError, "partition entry dimensions"):
            inspect_image(self.image)

    def test_rejects_truncated_file(self):
        self.image.write_bytes(raw_image()[:-1])
        with self.assertRaisesRegex(ValueError, "complete 512-byte sectors"):
            inspect_image(self.image)

    def test_rejects_directory(self):
        self.image.mkdir()
        with self.assertRaisesRegex(ValueError, "expected a regular image file"):
            inspect_image(self.image)


if __name__ == "__main__":
    unittest.main(verbosity=2)
