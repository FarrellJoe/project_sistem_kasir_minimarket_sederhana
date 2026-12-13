import json, unittest, tempfile, os, sys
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


REAL = None


def real_tokens():
    global REAL
    if REAL is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "brand/tokens.json")
        with open(os.path.abspath(path), encoding="utf-8") as fh:
            REAL = json.load(fh)
    return REAL


class BrandAuditColors(unittest.TestCase):
    def _write(self, files):
        d = tempfile.mkdtemp()
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        return d

    def test_flags_tailwind_hue_outside_ramp(self):
        d = self._write({"a.jsx": '<div className="bg-emerald-50 text-emerald-700" />'})
        kinds = [f.kind for f in ba.audit_jsx(d, TOK)]
        self.assertIn("hex-outside-palette", kinds)

    def test_allows_ramp_hue(self):
        d = self._write({"a.jsx": '<div className="bg-green-50 text-green-700" />'})
        self.assertEqual([], [f for f in ba.audit_jsx(d, real_tokens()) if f.kind == "hex-outside-palette"])

    def test_flags_arbitrary_font_size_outside_scale(self):
        d = self._write({"a.jsx": '<span className="text-[21px]" />'})
        self.assertIn("type-outside-scale", [f.kind for f in ba.audit_jsx(d, TOK)])

    def test_allows_scale_font_size(self):
        d = self._write({"a.jsx": '<span className="text-[36px]" />'})
        self.assertEqual([], [f for f in ba.audit_jsx(d, real_tokens()) if f.kind == "type-outside-scale"])

    def test_flags_hex_in_tailwind_config(self):
        d = self._write({"tailwind.config.js": "colors: { sidebar: { hover: '#3E3A9E' } }"})
        self.assertIn("hex-outside-palette", [f.kind for f in ba.audit_config(d, TOK)])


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
