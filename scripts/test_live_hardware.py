"""Synthetic metadata trees test collector behavior, not physical hardware."""
from pathlib import Path
import tempfile
import unittest
from collect_live_hardware import collect, LIMIT


class LiveMetadataTests(unittest.TestCase):
    def test_missing_fields_never_qualify(self):
        with tempfile.TemporaryDirectory() as directory:
            report = collect(Path(directory))
            self.assertIn('FAIL', report['ufs']['observation'])
            self.assertFalse(report['physical_qualification'])
            self.assertTrue(report['errors'])

    def test_disabled_dt_does_not_override_registered_host(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status = root/'sys/firmware/devicetree/base/soc/ufshci@112b0000/status'
            status.parent.mkdir(parents=True); status.write_bytes(b'disabled\0')
            self.assertNotIn('FAIL', collect(root)['ufs']['observation'])
            (root/'sys/bus/platform/devices/112b0000.ufshci').mkdir(parents=True)
            self.assertIn('FAIL', collect(root)['ufs']['observation'])
            self.assertFalse(collect(root)['physical_qualification'])

    def test_bounded_metadata_and_no_disk_access(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root/'proc/asound/cards'
            path.parent.mkdir(parents=True); path.write_bytes(b'x'*(LIMIT+1))
            (root/'dev').mkdir(); disk = root/'dev/sda'; disk.write_bytes(b'untouched')
            report = collect(root)
            self.assertIsNone(report['audio_cards'])
            self.assertTrue(any(e['error']=='exceeds metadata limit' for e in report['errors']))
            self.assertEqual(disk.read_bytes(), b'untouched')


if __name__ == '__main__':
    unittest.main(verbosity=2)
