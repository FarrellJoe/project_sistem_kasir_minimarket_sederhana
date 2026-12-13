import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MURNI = os.path.join(REPO, "versi-murni")
PAGES = ["dashboard", "kasir", "produk", "stok", "riwayat", "laporan", "pengguna", "pengaturan", "login"]
LEGACY = [r"(?<!app-)sidebar__brand", r"(?<!app-)pos-brand", r"(?<!app-)products-brand",
          r"(?<!app-)brand__mark", r"(?<!app-)brand__icon", r"(?<!app-)brand__name"]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class BrandMarkup(unittest.TestCase):
    def test_every_page_uses_shared_classes(self):
        for page in PAGES:
            html = read(os.path.join(MURNI, page + ".html"))
            self.assertIn("app-brand", html, page)
            self.assertIn('class="app-brand__tile"', html, page)
            self.assertIn("logo-symbol@2x.png", html, page)

    def test_no_legacy_brand_classes(self):
        for page in PAGES:
            html = read(os.path.join(MURNI, page + ".html"))
            for legacy in LEGACY:
                self.assertIsNone(re.search(legacy, html), f"{page}.html masih memakai {legacy}")

    def test_login_uses_large_tile(self):
        html = read(os.path.join(MURNI, "login.html"))
        self.assertIn("app-brand--lg", html)
        self.assertIn("Sistem POS Minimarket", html)

    def test_no_magic_pixel_logo(self):
        css = read(os.path.join(MURNI, "assets/css/style.css"))
        self.assertNotIn("width: 128px", css)
        self.assertNotIn("width: 88px", css)
        for name in ("dashboard.css", "cashier.css", "products.css"):
            other = read(os.path.join(MURNI, "assets/css", name))
            self.assertNotIn("width: 88px", other, name)

    def test_one_structure_only(self):
        """Semua halaman memakai jumlah tile yang sama: satu per halaman."""
        for page in PAGES:
            html = read(os.path.join(MURNI, page + ".html"))
            self.assertEqual(1, html.count('class="app-brand__tile"'), page)


if __name__ == "__main__":
    unittest.main()
