import json
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


TOKENS = json.loads(read(os.path.join(REPO, "brand/tokens.json")))

PAGES = ["dashboard", "kasir", "produk", "stok", "riwayat", "laporan", "pengguna", "pengaturan", "login"]


def css_vars(path):
    text = read(path)
    block = re.search(r":root\s*\{(.*?)\}", text, re.S)
    if not block:
        return {}
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;]+);", block.group(1))}


def resolve(name, table, depth=0):
    v = table.get(name)
    if v is None or depth > 5:
        return v
    m = re.match(r"var\((--[A-Za-z0-9_-]+)\)$", v.strip())
    if m:
        return resolve(m.group(1), table, depth + 1)
    return v


class CssTokenSync(unittest.TestCase):
    def test_style_css_has_every_ramp_value(self):
        table = css_vars(os.path.join(REPO, "versi-murni/assets/css/style.css"))
        for name, value in TOKENS["color"].items():
            self.assertIn("--" + name, table, f"ramp {name} tidak ada di :root")
            self.assertEqual(value.upper(), resolve("--" + name, table).strip().upper(), name)

    def test_style_css_has_every_semantic_alias(self):
        table = css_vars(os.path.join(REPO, "versi-murni/assets/css/style.css"))
        for alias, target in TOKENS["semantic"].items():
            self.assertIn("--" + alias, table, f"alias {alias} tidak ada di :root")
            want = target.upper() if target.startswith("#") else TOKENS["color"][target].upper()
            self.assertEqual(want, resolve("--" + alias, table).strip().upper(), alias)

    def test_index_css_has_every_semantic_alias(self):
        table = css_vars(os.path.join(REPO, "versi-lanjutan/src/index.css"))
        for alias in TOKENS["semantic"]:
            self.assertIn("--" + alias, table, f"alias {alias} tidak ada di index.css")

    def test_tailwind_config_carries_ramp(self):
        cfg = read(os.path.join(REPO, "versi-lanjutan/tailwind.config.js"))
        for name, value in TOKENS["color"].items():
            self.assertIn(value.upper(), cfg.upper(), f"{name} {value} tidak ada di tailwind")
        for alias in TOKENS["semantic"]:
            self.assertIn(alias, cfg, f"alias {alias} tidak ada di tailwind")


class FontLoading(unittest.TestCase):
    def test_pages_reference_poppins_and_inter(self):
        for page in PAGES:
            path = os.path.join(REPO, "versi-murni", page + ".html")
            html = read(path)
            self.assertIn("Poppins", html, f"{page}.html tidak memuat Poppins")
            self.assertIn("Inter", html, f"{page}.html tidak memuat Inter")

    def test_react_index_references_fonts(self):
        html = read(os.path.join(REPO, "versi-lanjutan/index.html"))
        self.assertIn("Poppins", html)
        self.assertIn("Inter", html)


if __name__ == "__main__":
    unittest.main()
