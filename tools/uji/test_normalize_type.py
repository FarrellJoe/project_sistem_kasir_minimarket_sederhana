import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import normalize_css as nc

SCALE = [12, 13, 14, 16, 18, 24, 32, 36]


class FontSizeMap(unittest.TestCase):
    def test_within_one_pixel_is_fixed(self):
        self.assertEqual(24, nc.map_font_size(23, SCALE))
        self.assertEqual(18, nc.map_font_size(19, SCALE))
        self.assertEqual(18, nc.map_font_size(17, SCALE))
        self.assertEqual(14, nc.map_font_size(15, SCALE))

    def test_far_values_are_left_alone(self):
        self.assertIsNone(nc.map_font_size(21, SCALE))
        self.assertIsNone(nc.map_font_size(56, SCALE))
        self.assertIsNone(nc.map_font_size(78, SCALE))
        self.assertIsNone(nc.map_font_size(28, SCALE))

    def test_exact_values_unchanged(self):
        for v in SCALE:
            self.assertEqual(v, nc.map_font_size(v, SCALE))

    def test_never_widens_beyond_one_pixel(self):
        for px in range(8, 90):
            new = nc.map_font_size(px, SCALE)
            if new is not None:
                self.assertLessEqual(abs(new - px), 1, f"{px} -> {new}")

    def test_css_application_only_touches_font_size(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.css")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(".a{font-size:23px;line-height:23px}\n.b{font-size:21px}\n")
        nc.normalize_font_size(d, SCALE, dry_run=False)
        with open(p, encoding="utf-8") as fh:
            out = fh.read()
        self.assertIn("font-size:24px", out)
        self.assertIn("line-height:23px", out)
        self.assertIn("font-size:21px", out)


if __name__ == "__main__":
    unittest.main()
