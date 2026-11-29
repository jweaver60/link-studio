import unittest

from link_studio.__main__ import build_parser


class CommandLineTests(unittest.TestCase):
    def test_virtual_camera_flag_defaults_to_off(self):
        args = build_parser().parse_args([])
        self.assertFalse(args.virtual_camera)

    def test_virtual_camera_flag_enables_autostart(self):
        args = build_parser().parse_args(["--virtual-camera"])
        self.assertTrue(args.virtual_camera)


if __name__ == "__main__":
    unittest.main()
