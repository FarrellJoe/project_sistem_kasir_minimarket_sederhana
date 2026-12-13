import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(REPO, "versi-lanjutan/src")
LAYOUT = os.path.join(SRC, "components/Layout.jsx")
LOGIN = os.path.join(SRC, "pages/Login.jsx")
BRAND = os.path.join(SRC, "components/BrandMark.jsx")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class ReactBrand(unittest.TestCase):
    def test_component_exists_and_uses_canonical_asset(self):
        self.assertTrue(os.path.exists(BRAND), "BrandMark.jsx belum ada")
        src = read(BRAND)
        self.assertIn("logo-symbol@2x.png", src)
        self.assertIn("size", src)

    def test_layout_uses_component(self):
        src = read(LAYOUT)
        self.assertIn("BrandMark", src)
        self.assertNotIn("brahamart-mark.png", src)
        self.assertNotIn("h-[88px]", src)
        self.assertNotIn("rounded-[9px]", src)

    def test_login_uses_large_variant(self):
        src = read(LOGIN)
        self.assertIn("BrandMark", src)
        self.assertIn('size="lg"', src)
        self.assertNotIn("brahamart-mark.png", src)
        self.assertIn("Sistem POS Minimarket", src)
        self.assertNotIn("Sistem POS Minimarket Sederhana", src)

    def test_no_hardcoded_hex_background(self):
        for path in (BRAND, LAYOUT):
            src = read(path)
            self.assertIsNone(re.search(r"bg-\[#[0-9A-Fa-f]", src), path)


if __name__ == "__main__":
    unittest.main()
