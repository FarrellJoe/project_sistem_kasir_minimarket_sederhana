import json
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOC = os.path.join(REPO, "docs/brand-guidelines.md")
HTML = os.path.join(REPO, "docs/brand-guidelines.html")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


TOKENS = json.loads(read(os.path.join(REPO, "brand/tokens.json")))


class BrandDoc(unittest.TestCase):
    def setUp(self):
        self.doc = read(DOC)

    def test_every_palette_value_appears(self):
        for name, value in TOKENS["color"].items():
            self.assertIn(value.upper(), self.doc.upper(), f"{name} {value} tidak ada di dokumen")

    def test_every_semantic_alias_named(self):
        for alias in TOKENS["semantic"]:
            self.assertIn(alias, self.doc, f"alias {alias} tidak disebut")

    def test_logo_rules_present(self):
        for needle in ("logo-symbol@3x", "24 px", "36 px", "32 px", "48 px", "ruang lindung"):
            self.assertIn(needle.lower(), self.doc.lower(), needle)

    def test_radius_and_type_scale_present(self):
        self.assertIn("9999", self.doc)
        self.assertIn("Poppins", self.doc)
        self.assertIn("Inter", self.doc)

    def test_deliberate_deviations_section(self):
        self.assertIn("Selisih yang disengaja", self.doc)

    def test_pdf_embeds_brand_fonts(self):
        with open(os.path.join(REPO, "docs/Brand Guidelines - Brahamart.pdf"), "rb") as fh:
            raw = fh.read()
        fonts = {f.decode() for f in re.findall(rb"/BaseFont\s*/([A-Za-z0-9+\-]+)", raw)}
        joined = " ".join(fonts)
        self.assertIn("Inter", joined, f"PDF tidak meng-embed Inter: {sorted(fonts)}")
        self.assertIn("Poppins", joined, f"PDF tidak meng-embed Poppins: {sorted(fonts)}")

    def test_html_version_exists_for_pdf(self):
        self.assertTrue(os.path.exists(HTML))
        self.assertIn("<html", read(HTML).lower())


if __name__ == "__main__":
    unittest.main()
