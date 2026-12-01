"""Verify the external candidate's signed kernel command line policy."""
import unittest

from debian_external import verify_root_option


class ExternalConfigurationTests(unittest.TestCase):
    def test_accepts_root_relative_to_the_selected_kernel(self):
        verify_root_option("console=tty0 root=PARTUUID=%U/PARTNROFF=1 rw rootwait")

    def test_rejects_internal_and_ambiguous_root_paths(self):
        for cmdline in (
            "root=/dev/mmcblk0p3 rootwait",
            "root=PARTUUID=%U/PARTNROFF=1 root=/dev/nvme0n1p3 rootwait",
            "root=PARTUUID=%U/PARTNROFF=1",
        ):
            with self.subTest(cmdline=cmdline), self.assertRaises(ValueError):
                verify_root_option(cmdline)


if __name__ == "__main__":
    unittest.main(verbosity=2)
