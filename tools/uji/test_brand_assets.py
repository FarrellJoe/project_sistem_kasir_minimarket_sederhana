import os
import sys
import tempfile
import unittest

import importlib.util

HAVE_PIL = importlib.util.find_spec("PIL") is not None
if HAVE_PIL:
    from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_brand_assets as mb


@unittest.skipUnless(HAVE_PIL, "butuh Pillow untuk membuat aset")
class BrandAssets(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.out = mb.build(self.dir)

    def _img(self, name):
        with Image.open(os.path.join(self.dir, name)) as im:
            return im.convert("RGBA")

    def test_symbol_is_tightly_cropped(self):
        im = self._img("logo-symbol@3x.png")
        self.assertEqual((96, 96), im.size)
        box = im.split()[-1].getbbox()
        self.assertLessEqual(abs(box[0]), 2)
        self.assertLessEqual(abs(box[1]), 2)
        self.assertGreaterEqual(min(box[2], box[3]), 94)

    def test_symbol_scales_exist(self):
        self.assertEqual(32, self._img("logo-symbol@1x.png").size[0])
        self.assertEqual(64, self._img("logo-symbol@2x.png").size[0])

    def test_symbol_keeps_aspect(self):
        """Potongan 189x185 tidak boleh dipaksa jadi persegi dengan cara memelarkan."""
        im = self._img("logo-symbol@3x.png")
        box = im.split()[-1].getbbox()
        w, h = box[2] - box[0], box[3] - box[1]
        self.assertAlmostEqual(w / h, 189 / 185, delta=0.05)

    def test_lockup_exists_and_has_alpha(self):
        im = self._img("logo-lockup.png")
        self.assertEqual("RGBA", im.mode)
        self.assertGreater(im.size[0], im.size[1])


if __name__ == "__main__":
    unittest.main()
