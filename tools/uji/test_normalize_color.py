import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import normalize_css as nc

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAP = json.load(open(os.path.join(REPO, "brand/color-map.json"), encoding="utf-8"))
TOK = json.load(open(os.path.join(REPO, "brand/tokens.json"), encoding="utf-8"))


class ColorMap(unittest.TestCase):
    def test_maps_known_values(self):
        self.assertEqual("#F1F5F9", nc.map_color("#eef2f7", MAP))
        self.assertEqual("#C7D2FE", nc.map_color("#D7D8F4", MAP))

    def test_unmapped_raises(self):
        with self.assertRaises(nc.UnmappedColor):
            nc.map_color("#123456", MAP)

    def test_never_maps_to_itself(self):
        for src, dst in MAP.items():
            self.assertNotEqual(src.upper(), dst.upper(), src)

    def test_every_target_is_in_palette(self):
        palette = {v.upper() for v in TOK["color"].values()}
        palette |= {v.upper() for v in TOK["semantic"].values() if v.startswith("#")}
        for src, dst in MAP.items():
            self.assertIn(dst.upper(), palette, f"{src} -> {dst} bukan warna palet")

    def test_normalize_is_idempotent(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.css")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(".a{color:#eef2f7}\n.b{background:#4F46E5}\n")
        nc.normalize_color(d, MAP, palette={v.upper() for v in TOK["color"].values()}, dry_run=False)
        with open(p, encoding="utf-8") as fh:
            once = fh.read()
        nc.normalize_color(d, MAP, palette={v.upper() for v in TOK["color"].values()}, dry_run=False)
        with open(p, encoding="utf-8") as fh:
            twice = fh.read()
        self.assertEqual(once, twice)
        self.assertIn("#F1F5F9", once)
        self.assertIn("#4F46E5", once)


if __name__ == "__main__":
    unittest.main()
