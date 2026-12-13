import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import normalize_css as nc

ALLOWED = {"sm": 8, "md": 12, "full": 9999}


class RadiusMap(unittest.TestCase):
    def test_nearest_under_threshold(self):
        self.assertEqual(8, nc.map_radius(7, ALLOWED))
        self.assertEqual(8, nc.map_radius(6, ALLOWED))
        self.assertEqual(8, nc.map_radius(2, ALLOWED))
        self.assertEqual(12, nc.map_radius(14, ALLOWED))
        self.assertEqual(12, nc.map_radius(16, ALLOWED))
        self.assertEqual(12, nc.map_radius(20, ALLOWED))

    def test_tie_prefers_smaller(self):
        self.assertEqual(8, nc.map_radius(10, ALLOWED))
        self.assertEqual(8, nc.map_radius(9, ALLOWED))

    def test_pill_threshold(self):
        self.assertEqual(9999, nc.map_radius(99, ALLOWED))
        self.assertEqual(9999, nc.map_radius(100, ALLOWED))
        self.assertEqual(9999, nc.map_radius(9999, ALLOWED))

    def test_allowed_values_unchanged(self):
        for v in (8, 12, 9999):
            self.assertEqual(v, nc.map_radius(v, ALLOWED))

    def test_percent_maps_to_pill(self):
        """Semua pemakaian 50% di repo ada pada elemen persegi (avatar, dot, spinner)."""
        self.assertEqual(9999, nc.map_radius("50%", ALLOWED))
        self.assertEqual(9999, nc.map_radius("100%", ALLOWED))

    def test_idempotent_on_css(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.css")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(".a{border-radius:7px}\n.b{border-radius:9999px}\n.c{border-radius:0}\n")
        nc.normalize_radius(d, ALLOWED, dry_run=False)
        with open(p, encoding="utf-8") as fh:
            first = fh.read()
        nc.normalize_radius(d, ALLOWED, dry_run=False)
        with open(p, encoding="utf-8") as fh:
            second = fh.read()
        self.assertEqual(first, second)
        self.assertIn("border-radius:8px", first)
        self.assertIn("border-radius:0", first)


if __name__ == "__main__":
    unittest.main()
