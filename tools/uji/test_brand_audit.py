import unittest, tempfile, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import brand_audit as ba

TOK = {"color": {"slate-50": "#F8FAFC", "indigo-500": "#4F46E5"},
       "semantic": {"primary": "indigo-500", "surface": "#FFFFFF"},
       "radius": {"sm": 8, "md": 12, "full": 9999},
       "type": {"body": 14}, "space": [4, 8, 12, 16, 24, 32]}


def _write(text, name):
    d = tempfile.mkdtemp()
    with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
        fh.write(text)
    return d


def tmpcss(text):
    return _write(text, "a.css")


class BrandsAuditCss(unittest.TestCase):
    def test_flags_hex_outside_palette(self):
        d = tmpcss(":root{--primary:#4F46E5}\n.x{color:#c81e1e}\n")
        kinds = [f.kind for f in ba.audit_css(d, TOK)]
        self.assertIn("hex-outside-palette", kinds)

    def test_flags_bad_radius(self):
        d = tmpcss(".x{border-radius:7px}\n")
        self.assertIn("radius-not-allowed", [f.kind for f in ba.audit_css(d, TOK)])

    def test_allows_palette_value(self):
        d = tmpcss(".x{background:#4F46E5}\n")
        self.assertEqual([], ba.audit_css(d, TOK))

    def test_flags_undefined_css_var(self):
        d = tmpcss(":root{--a:1px}\n.x{margin:var(--b)}\n")
        self.assertIn("undefined-css-var", [f.kind for f in ba.audit_css(d, TOK)])

    def test_allows_css_keywords(self):
        d = tmpcss(".x{border-radius:inherit}\n.y{border-radius:0}\n")
        self.assertEqual([], [f for f in ba.audit_css(d, TOK) if f.kind == "radius-not-allowed"])

    def test_allows_inherit_font(self):
        d = tmpcss(".x{font-family:inherit}\n")
        self.assertEqual([], [f for f in ba.audit_css(d, TOK) if f.kind == "font-not-allowed"])

    def test_flags_font_family_outside_tokens(self):
        d = tmpcss(".x{font-family:'Poppins',sans-serif}\n")
        self.assertIn("font-not-allowed", [f.kind for f in ba.audit_css(d, TOK)])

    def test_allows_token_font_family(self):
        d = tmpcss(".x{font-family:var(--font-heading)}\n:root{--font-heading:'Poppins'}\n")
        self.assertEqual([], [f for f in ba.audit_css(d, TOK) if f.kind == "font-not-allowed"])


class BrandAuditJsx(unittest.TestCase):
    def _jsx(self, text):
        return _write(text, "a.jsx")

    def test_flags_dynamic_tailwind_color(self):
        d = self._jsx("const c = `text-${x}-700`")
        self.assertIn("dynamic-tailwind-class", [f.kind for f in ba.audit_jsx(d, TOK)])

    def test_flags_rounded_outside_map(self):
        d = self._jsx('<div className="rounded-2xl" />')
        self.assertIn("radius-not-allowed", [f.kind for f in ba.audit_jsx(d, TOK)])

    def test_allows_rounded_declared_in_tailwind(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "tailwind.config.js"), "w", encoding="utf-8") as fh:
            fh.write("borderRadius: { sm: '8px', md: '12px', card: '12px' }")
        with open(os.path.join(d, "a.jsx"), "w", encoding="utf-8") as fh:
            fh.write('<div className="rounded-card" />')
        self.assertEqual([], [f for f in ba.audit_jsx(d, TOK) if f.kind == "radius-not-allowed"])

    def test_allows_mapped_rounded(self):
        d = self._jsx('<div className="rounded-lg" />')
        self.assertEqual([f for f in ba.audit_jsx(d, TOK) if f.kind == "radius-not-allowed"], [])


if __name__ == "__main__":
    unittest.main()
