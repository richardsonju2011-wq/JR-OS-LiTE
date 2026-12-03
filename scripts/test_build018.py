"""Regression guards for release metadata, startup failure and guest extraction."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

import build_metadata
import desktop

spec = importlib.util.spec_from_file_location('prepare_arm64', Path(__file__).resolve().parents[1]/'android/prepare-arm64.py')
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


class Build018Tests(unittest.TestCase):
    def test_installed_metadata_tracks_source(self):
        source = Path(build_metadata.__file__).parent
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ('build_metadata', 'desktop_mode', 'shell', 'desktop', 'android_emulator', 'android_runtime', 'android_apps', 'installer', 'inspect_image'):
                (target/(name+'.py')).write_bytes((source/(name+'.py')).read_bytes())
            original = build_metadata.label(target)
            self.assertIn('Build '+build_metadata.BUILD, original)
            (target/'desktop.py').write_text('# different source')
            self.assertNotEqual(original, build_metadata.label(target))

    def test_guest_extract_does_not_follow_zip_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root/'guest.zip'
            with zipfile.ZipFile(archive, 'w') as zipped:
                for name in ('kernel-ranchu', 'ramdisk.img', 'system.img', 'source.properties'):
                    zipped.writestr('../../'+name, b'test fixture')
                zipped.writestr('../../not-selected', b'ignored')
            output = root/'output'; output.mkdir()
            prepare.extract(archive, output)
            self.assertEqual(len(list(output.iterdir())), 4)
            self.assertFalse((root/'kernel-ranchu').exists())
            with self.assertRaises(FileExistsError): prepare.extract(archive, output)

    def test_startup_failure_is_visible_and_progress_stops(self):
        ui = desktop.Desktop.__new__(desktop.Desktop)
        process = Mock(); process.poll.return_value = 1
        ui.guest = process
        ui.progress = Mock()
        ui.message = Mock()
        ui.guest_errors = tempfile.TemporaryFile(mode='w+b')
        ui.guest_errors.write(b'Android emulator: Insufficient available RAM')
        desktop.Desktop.monitor_guest(ui, process)
        self.assertIsNone(ui.guest)
        self.assertIsNone(ui.guest_errors)
        ui.progress.stop.assert_called_once()
        self.assertIn('Insufficient available RAM', ui.message.set.call_args.args[0])

    def test_background_status_does_not_swallow_app_launch_after_ready(self):
        ui = desktop.Desktop.__new__(desktop.Desktop)
        process = Mock(); process.poll.return_value = None
        ui.guest = process
        ui.guest_ready_reported = True
        ui.busy = False
        ui.root = Mock()
        ui.request = Mock()
        ui.monitor_guest(process)
        ui.request.assert_not_called()
        ui.root.after.assert_called_once()


if __name__ == '__main__': unittest.main(verbosity=2)
