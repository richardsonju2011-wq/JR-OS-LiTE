"""Earlier passes cannot qualify changed composition inputs."""
import hashlib,importlib.util,tempfile,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('qualified',Path(__file__).resolve().parents[1]/'release/check-qualified-compose-inputs.py')
qualified=importlib.util.module_from_spec(spec);spec.loader.exec_module(qualified)

class QualifiedInputsTests(unittest.TestCase):
    def test_actual_files_match_then_changed_input_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'rootfs';path.write_bytes(b'original actual test bytes')
            expected={'rootfs':hashlib.sha256(path.read_bytes()).hexdigest()}
            self.assertFalse(qualified.verify(expected,{'rootfs':path})['repeated_runtime_tests'])
            path.write_bytes(b'changed actual test bytes')
            with self.assertRaises(ValueError):qualified.verify(expected,{'rootfs':path})
            with self.assertRaises(ValueError):qualified.verify(expected,{})
    def test_directory_cannot_stand_in_for_regular_image(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):qualified.digest(Path(directory))
if __name__=='__main__':unittest.main()
