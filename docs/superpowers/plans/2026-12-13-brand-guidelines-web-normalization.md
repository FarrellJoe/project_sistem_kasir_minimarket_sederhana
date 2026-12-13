# Brand Guidelines & Normalisasi Web — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menegakkan satu spesifikasi brand di kedua varian web (aset logo, token warna, radius, skala tipe) supaya Figma dan web bisa disamakan pada satu sumber angka.

**Architecture:** Satu berkas kanonik `brand/tokens.json` menjadi sumber tunggal warna, radius, skala tipe, dan spasi. CSS `:root` kedua varian serta `tailwind.config.js` harus cocok dengannya, dan `tools/brand_audit.py` memeriksa kecocokan itu sekaligus memindai sisa nilai liar. Aset logo dihasilkan skrip dari PNG sumber ke `brand/`, lalu disalin ke folder aset tiap varian. Markup logo disatukan jadi satu struktur kelas `.app-brand`, dan normalisasi CSS dijalankan per berkas dengan tabel pemetaan yang bisa diaudit.

**Tech Stack:** HTML/CSS/JS statis (versi-murni), React 18 + Vite + Tailwind (versi-lanjutan), Python 3.14 stdlib + Pillow 13 untuk skrip, node 26 untuk Tailwind.

**Spec:** `docs/superpowers/specs/2026-12-13-brand-guidelines-figma-parity-design.md`

## Global Constraints

- Palet kanonik: ramp 35 nilai + 14 alias semantik, persis seperti §9.3 spec. Tidak ada hex lain di CSS/JSX.
- Radius sah: 8, 12, 9999 (§9.4). Ukuran teks isi minimum 14 px (§9.2).
- Font sah: Poppins (judul) dan Inter (isi). Tidak ada keluarga ketiga.
- Logo: raster 1x/2x/3x; simbol 24 px di dalam tile putih 36 px radius 8; login tile 48 px dengan simbol 32 px; clear space 12 px di luar tile; gap wordmark 10 px.
- Wordmark "Brahamart", sub-label "Sistem POS Minimarket".
- Normalisasi tipe hanya bila selisih ≤ 1 px; 56 px dan 78 px (emoji) dikecualikan.
- Tidak ada perubahan padding/margin di iterasi ini.
- Kedua varian harus sama secara visual setiap task selesai.
- Commit lokal per task (tanpa push). Pengguna bisa meminta berhenti commit kapan saja.
- Skrip Python hanya memakai stdlib + Pillow; tidak ada pip install.

## Review Focus

- **Font tidak termuat.** Poppins/Inter diasumsikan ada; bila `<link>` Google Fonts hilang di satu halaman, teks jatuh ke system-ui dan paritas rusak tanpa error. Test: audit memastikan setiap HTML punya rujukan font.
- **Logo di latar terang.** Lockup versi gelap dipakai di panel putih akan hilang; test memastikan setiap pemakaian lockup cocok dengan latarnya.
- **Login kontras.** Simbol berwarna di atas indigo nyaris tak terbaca; test memastikan login memakai tile, bukan simbol telanjang.
- **Layar HiDPI.** Ekspor 1x saja akan buram di perangkat 2x; test memastikan berkas @2x dan @3x ada dan >= 2x/3x ukuran 1x.
- **Tailwind purge.** Kelas warna yang dirangkai dinamis (`text-${x}-700`) dibuang saat build; test memastikan tidak ada nama kelas dinamis pada warna.
- **CSS var tak terdefinisi.** `var(--foo)` yang tidak ada di `:root` menghasilkan warna transparan tanpa error; audit mode CSS memeriksa setiap `var(--x)` punya definisi.

---

### Task 1: Skrip audit brand (mode CSS + JSX)

**Files:**
- Create: `brand/tokens.json`
- Create: `tools/brand_audit.py`
- Create: `tools/uji/test_brand_audit.py`
- Test: `tools/uji/test_brand_audit.py`

**Interfaces:**
- Consumes: tidak ada.
- Produces: `brand_audit.audit_css(root: str, tokens: dict) -> list[Finding]`, `brand_audit.audit_jsx(root: str, tokens: dict) -> list[Finding]`, `brand_audit.load_tokens(path: str) -> dict`, `Finding = namedtuple("Finding", "path line kind value")`. CLI: `python3 tools/brand_audit.py --mode css|jsx --root DIR` exit 1 bila ada temuan.

- [ ] **Step 1: Tulis `brand/tokens.json`** dengan isi persis §9.3–§9.4 spec: kunci `color` (35 ramp), `semantic` (14 alias, nilainya merujuk nama ramp), `radius` `{"sm":8,"md":12,"full":9999}`, `type` (9 langkah), `space` `[4,8,12,16,24,32]`.

- [ ] **Step 2: Tulis test yang gagal**

```python
import unittest, tempfile, os, json, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import brand_audit as ba

TOK = {"color": {"slate-50": "#F8FAFC", "indigo-500": "#4F46E5"},
       "semantic": {"primary": "indigo-500", "surface": "#FFFFFF"},
       "radius": {"sm": 8, "md": 12, "full": 9999},
       "type": {"body": 14}, "space": [4, 8, 12, 16, 24, 32]}

class T(unittest.TestCase):
    def test_flags_hex_outside_palette(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.css"), "w").write(":root{--primary:#4F46E5}\n.x{color:#c81e1e}\n")
        kinds = [f.kind for f in ba.audit_css(d, TOK)]
        self.assertIn("hex-outside-palette", kinds)

    def test_flags_bad_radius(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.css"), "w").write(".x{border-radius:7px}\n")
        self.assertIn("radius-not-allowed", [f.kind for f in ba.audit_css(d, TOK)])

    def test_allows_palette_value(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.css"), "w").write(".x{background:#4F46E5}\n")
        self.assertEqual([], ba.audit_css(d, TOK))

    def test_flags_undefined_var(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.css"), "w").write(":root{--a:1px}\n.x{margin:var(--b)}\n")
        self.assertIn("undefined-css-var", [f.kind for f in ba.audit_css(d, TOK)])

    def test_flags_dynamic_tailwind_color(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.jsx"), "w").write('const c = `text-${x}-700`')
        self.assertIn("dynamic-tailwind-class", [f.kind for f in ba.audit_jsx(d, TOK)])

    def test_flags_rounded_outside_map(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.jsx"), "w").write('<div className="rounded-2xl" />')
        self.assertIn("radius-not-allowed", [f.kind for f in ba.audit_jsx(d, TOK)])
```

- [ ] **Step 3: Jalankan test, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_brand_audit -v`
Expected: FAIL karena modul `brand_audit` belum ada.

- [ ] **Step 4: Implementasi `tools/brand_audit.py`** dengan regex heksadesimal `#[0-9A-Fa-f]{3,8}`, set radius sah dari tokens, pemindaian `var(--x)` terhadap definisi `--x:` di seluruh berkas CSS, peta `rounded-lg|xl|full` → 8/12/9999, dan deteksi template string Tailwind.

- [ ] **Step 5: Jalankan test, pastikan lulus**

Run: `python3 -m unittest tools.uji.test_brand_audit -v`
Expected: PASS 6 test.

- [ ] **Step 6: Jalankan audit nyata, catat baseline**

Run: `python3 tools/brand_audit.py --mode css --root versi-murni` dan `--mode jsx --root versi-lanjutan`
Expected: exit 1 dengan ratusan temuan. Simpan keluarannya ke `docs/superpowers/specs/baseline-audit.txt`. Angka awal wajib tercatat sebelum normalisasi.

- [ ] **Step 7: Commit**

```bash
git add brand/tokens.json tools/brand_audit.py tools/uji/test_brand_audit.py docs/superpowers/specs/baseline-audit.txt
git commit -m "feat(brand): token kanonik + skrip audit CSS/JSX"
```

---

### Task 2: Aset logo kanonik

**Files:**
- Create: `tools/make_brand_assets.py`
- Create: `brand/logo-symbol@1x.png`, `@2x`, `@3x`, `brand/logo-lockup.png`
- Modify: `versi-murni/assets/img/` (salinan), `versi-lanjutan/public/brand/` (salinan)
- Test: `tools/uji/test_brand_assets.py`

**Interfaces:**
- Consumes: `brand/tokens.json` (tidak dipakai langsung).
- Produces: berkas PNG dengan nama di atas; `make_brand_assets.build(outdir: str) -> dict[str,int]` mengembalikan ukuran tiap berkas.

- [ ] **Step 1: Tulis test yang gagal**

```python
import unittest, tempfile, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_brand_assets as mb

class T(unittest.TestCase):
    def test_symbol_is_tightly_cropped(self):
        d = tempfile.mkdtemp(); out = mb.build(d)
        im = Image.open(os.path.join(d, "logo-symbol@3x.png")).convert("RGBA")
        self.assertEqual((96, 96), im.size)
        a = im.split()[-1].getbbox()
        self.assertLessEqual(abs(a[0]), 2); self.assertLessEqual(abs(a[1]), 2)
        self.assertGreaterEqual(min(a[2], a[3]), 94)

    def test_symbol_scales_exist(self):
        d = tempfile.mkdtemp(); mb.build(d)
        self.assertEqual(32, Image.open(os.path.join(d, "logo-symbol@1x.png")).size[0])
        self.assertEqual(64, Image.open(os.path.join(d, "logo-symbol@2x.png")).size[0])

    def test_lockup_exists_and_has_alpha(self):
        d = tempfile.mkdtemp(); mb.build(d)
        im = Image.open(os.path.join(d, "logo-lockup.png"))
        self.assertEqual("RGBA", im.mode)
        self.assertGreater(im.size[0], im.size[1])
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_brand_assets -v`
Expected: FAIL, modul belum ada.

- [ ] **Step 3: Implementasi `tools/make_brand_assets.py`**

Baca `versi-murni/assets/img/Brahamart_keranjang-removebg-preview.png`, ambil `alpha.getbbox()`, potong, resize ke 32/64/96 dengan LANCZOS. Untuk `logo-lockup.png`: ambil `Brahamart Logo Transparant Background.png`, potong ke bbox alfa, simpan apa adanya (warna asli, untuk latar terang). Tidak ada varian putih: wordmark putih di panel indigo dihasilkan CSS teks, bukan berkas gambar.

- [ ] **Step 4: Jalankan test, pastikan lulus**

Run: `python3 -m unittest tools.uji.test_brand_assets -v`
Expected: PASS 3 test.

- [ ] **Step 5: Hasilkan aset nyata dan salin ke kedua varian**

Run: `python3 tools/make_brand_assets.py --out brand --copy-to versi-murni/assets/img:versi-lanjutan/public/brand`
Expected: 4 berkas di `brand/`, 4 salinan di tiap folder tujuan, dan `git status` menampilkan berkas baru saja.

- [ ] **Step 6: Commit**

```bash
git add brand tools/make_brand_assets.py tools/uji/test_brand_assets.py versi-murni/assets/img versi-lanjutan/public/brand
git commit -m "feat(brand): aset logo kanonik hasil potong bbox"
```

---

### Task 3: Token di CSS dan Tailwind

**Files:**
- Modify: `versi-murni/assets/css/style.css:1-40` (blok `:root`)
- Modify: `versi-lanjutan/tailwind.config.js`
- Modify: `versi-lanjutan/src/index.css` (blok `:root` baru + base font)
- Test: `tools/uji/test_tokens_sync.py`

**Interfaces:**
- Consumes: `brand/tokens.json`.
- Produces: `:root` di kedua varian memuat 14 alias semantik dengan nama sama; `theme.extend.colors.ramp`, `theme.extend.colors.semantic`, `theme.extend.borderRadius` di Tailwind.

- [ ] **Step 1: Tulis test yang gagal** — membandingkan `brand/tokens.json` dengan blok `:root` di `style.css` dan `src/index.css` serta `tailwind.config.js`: setiap alias semantik harus ada di ketiganya dengan nilai ekuivalen, dan tidak ada alias yang hanya ada di satu tempat. Test kedua: setiap berkas `versi-murni/*.html` dan `versi-lanjutan/index.html` harus memuat rujukan `Poppins` dan `Inter` (link Google Fonts atau `@font-face`), karena tanpa itu paritas font gagal tanpa error.

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_tokens_sync -v`
Expected: FAIL (alias belum lengkap).

- [ ] **Step 3: Tulis ulang blok `:root`** `style.css` menjadi ramp 35 + alias 14, mempertahankan nama lama yang sudah dipakai (`--primary-600` dst.) sebagai alias ke nilai baru agar tidak memutus CSS lain di task ini.

- [ ] **Step 4: Tambahkan `:root` yang sama ke `src/index.css`** dan `theme.extend` di `tailwind.config.js` (warna ramp + semantic, borderRadius sm/md/full).

- [ ] **Step 5: Jalankan test, pastikan lulus**

Run: `python3 -m unittest tools.uji.test_tokens_sync -v`
Expected: PASS.

- [ ] **Step 6: Verifikasi build React tidak rusak**

Run: `cd versi-lanjutan && npx vite build`
Expected: build sukses, tidak ada error Tailwind.

- [ ] **Step 7: Commit**

```bash
git add versi-murni/assets/css/style.css versi-lanjutan/src/index.css versi-lanjutan/tailwind.config.js tools/uji/test_tokens_sync.py
git commit -m "feat(brand): token kanonik di CSS dan Tailwind"
```

---

### Task 4: Satu komponen brand di versi-murni

**Files:**
- Modify: `versi-murni/assets/css/style.css` (kelas `.app-brand`)
- Modify: `versi-murni/{dashboard,kasir,produk,stok,riwayat,laporan,pengguna,pengaturan,login}.html`
- Modify: `versi-murni/assets/css/{dashboard,cashier,products}.css` (hapus aturan brand lama)
- Test: `tools/uji/test_brand_markup.py`

**Interfaces:**
- Consumes: aset dari Task 2, token dari Task 3.
- Produces: kelas `.app-brand`, `.app-brand__tile`, `.app-brand__mark`, `.app-brand__name`, `.app-brand--lg` (login), dipakai oleh kesembilan halaman.

- [ ] **Step 1: Tulis test yang gagal**

```python
import unittest, os, re
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "versi-murni")
PAGES = ["dashboard","kasir","produk","stok","riwayat","laporan","pengguna","pengaturan","login"]

class T(unittest.TestCase):
    def test_every_page_uses_shared_classes(self):
        for p in PAGES:
            html = open(os.path.join(ROOT, p + ".html"), encoding="utf-8").read()
            self.assertIn("app-brand", html, p)
            self.assertIn('class="app-brand__tile"', html.replace("'", '"'), p)

    def test_no_legacy_brand_classes(self):
        for p in PAGES:
            html = open(os.path.join(ROOT, p + ".html"), encoding="utf-8").read()
            for legacy in ("sidebar__brand", "pos-brand", "products-brand", "brand__mark"):
                self.assertNotIn(legacy, html, f"{p} masih memakai {legacy}")

    def test_login_uses_large_tile(self):
        html = open(os.path.join(ROOT, "login.html"), encoding="utf-8").read()
        self.assertIn("app-brand--lg", html)

    def test_no_magic_88px(self):
        css = open(os.path.join(ROOT, "assets/css/style.css"), encoding="utf-8").read()
        self.assertNotIn("width: 128px", css)
        self.assertNotIn("width: 88px", css)
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_brand_markup -v`
Expected: FAIL pada semua halaman.

- [ ] **Step 3: Tambahkan CSS `.app-brand`** di `style.css`: flex, tinggi 64, gap 10, inset kiri 16; tile 36x36 putih radius 8; mark 24x24; name 18/600 Poppins; varian `--lg` dengan tile 48 radius 12 dan mark 32, name 24/700.

- [ ] **Step 4: Ganti markup di sembilan halaman** menjadi struktur yang sama, memakai `logo-symbol@1x/@2x` dengan `srcset`. Login memakai `app-brand--lg` dan wordmark putih.

- [ ] **Step 5: Hapus aturan CSS brand lama** dari `dashboard.css`, `cashier.css`, `products.css`, dan `style.css` (`brand__icon`, `brand__mark`).

- [ ] **Step 6: Jalankan test, pastikan lulus**

Run: `python3 -m unittest tools.uji.test_brand_markup -v`
Expected: PASS 4 test.

- [ ] **Step 7: Verifikasi visual manual** — buka `login.html`, `dashboard.html`, `produk.html` di browser, pastikan tile putih, simbol terbaca, wordmark "Brahamart" 18 px, dan tidak ada gambar ter-crop.

- [ ] **Step 8: Commit**

```bash
git add versi-murni tools/uji/test_brand_markup.py
git commit -m "feat(brand): satu komponen brand di sembilan halaman versi-murni"
```

---

### Task 5: Komponen brand di versi-lanjutan

**Files:**
- Modify: `versi-lanjutan/src/components/Layout.jsx`
- Modify: `versi-lanjutan/src/pages/Login.jsx`
- Test: `tools/uji/test_brand_markup_react.py`

**Interfaces:**
- Consumes: aset `/brand/logo-symbol@*.png` dari Task 2, kelas Tailwind dari Task 3.
- Produces: komponen lokal `BrandMark({ size = "md" })` di `Layout.jsx` yang dipakai sidebar; Login memakai `size="lg"`.

- [ ] **Step 1: Tulis test yang gagal** — memastikan `Layout.jsx` tidak lagi memuat kelas warna hardcoded (`bg-[#...]`), memakai `logo-symbol`, dan ada varian `lg` di `Login.jsx`.

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_brand_markup_react -v`
Expected: FAIL.

- [ ] **Step 3: Implementasi `BrandMark`** dengan tile 36 (`h-9 w-9 rounded-lg bg-white`) + `img` 24x24 + `span` 18/600; varian lg tile 48 (`h-12 w-12 rounded-xl`) + img 32.

- [ ] **Step 4: Jalankan test, pastikan lulus**

Run: `python3 -m unittest tools.uji.test_brand_markup_react -v`
Expected: PASS.

- [ ] **Step 5: Build dan cek visual**

Run: `cd versi-lanjutan && npx vite build`
Expected: sukses. Buka `npx vite preview` dan bandingkan sidebar dengan versi-murni.

- [ ] **Step 6: Commit**

```bash
git add versi-lanjutan/src tools/uji/test_brand_markup_react.py
git commit -m "feat(brand): BrandMark di React, paritas dengan versi-murni"
```

---

### Task 6: Normalisasi radius

**Files:**
- Create: `tools/normalize_css.py`
- Modify: sembilan berkas `versi-murni/assets/css/*.css`
- Test: `tools/uji/test_normalize_radius.py`

**Interfaces:**
- Consumes: `brand/tokens.json` (radius).
- Produces: `normalize_css.map_radius(px: float, allowed: dict) -> int` (pemetaan ke nilai terdekat, seri 8/12/9999) dan CLI `--dry-run` yang mencetak tabel `berkas:nilai -> nilai baru`.

- [ ] **Step 1: Tulis test yang gagal** — `map_radius(7)` → 8, `map_radius(10)` → 8, `map_radius(11)` → 12, `map_radius(20)` → 12, `map_radius(100)` → 9999, `map_radius(8)` → 8; dan idempoten (menjalankan dua kali tidak mengubah apa pun).

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_normalize_radius -v`
Expected: FAIL.

- [ ] **Step 3: Implementasi `tools/normalize_css.py`** dengan mode `radius` dan `--dry-run`, menulis tabel pemetaan ke `docs/superpowers/specs/radius-map.txt`.

- [ ] **Step 4: Jalankan dry-run dan periksa tabel**

Run: `python3 tools/normalize_css.py --mode radius --root versi-murni --dry-run`
Expected: 82 perubahan, semuanya ke 8/12/9999.

- [ ] **Step 5: Terapkan**

Run: `python3 tools/normalize_css.py --mode radius --root versi-murni`
Expected: selesai tanpa error; audit radius bersih.

- [ ] **Step 6: Jalankan test + audit**

Run: `python3 -m unittest tools.uji.test_normalize_radius -v` dan `python3 tools/brand_audit.py --mode css --root versi-murni`
Expected: radius-not-allowed = 0 (temuan jenis lain masih ada).

- [ ] **Step 7: Commit**

```bash
git add versi-murni/assets/css tools/normalize_css.py tools/uji/test_normalize_radius.py docs/superpowers/specs/radius-map.txt
git commit -m "refactor(brand): normalisasi radius ke 8/12/9999"
```

---

### Task 7: Normalisasi warna

**Files:**
- Modify: `tools/normalize_css.py` (mode `color`)
- Modify: sembilan berkas CSS versi-murni
- Create: `docs/superpowers/specs/color-map.txt`
- Test: `tools/uji/test_normalize_color.py`

**Interfaces:**
- Consumes: token dari Task 1 & 3.
- Produces: `normalize_css.map_color(hexv: str, mapping: dict) -> str`, gagal keras (`UnmappedColor`) untuk nilai tanpa pemetaan.

- [ ] **Step 1: Tulis test yang gagal** — `map_color("#c81e1e")` → `#B91C1C`; `map_color("#C3C0FF")` → `#C7D2FE`; nilai tak dikenal melempar `UnmappedColor`; idempoten.

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python3 -m unittest tools.uji.test_normalize_color -v`
Expected: FAIL.

- [ ] **Step 3: Hasilkan daftar nilai liar**

Run: `python3 tools/normalize_css.py --mode color --root versi-murni --dry-run`
Expected: mencetak 57 nilai unik + jumlah pemakaian, lalu berhenti dengan `UnmappedColor` pada nilai pertama.

- [ ] **Step 4: Lengkapi tabel pemetaan** di `docs/superpowers/specs/color-map.txt` untuk seluruh 57 nilai, mengikuti aturan §9.3 (klaster status → ramp, indigo liar → indigo ramp, abu liar → slate ramp). Setiap baris: hex asal, jumlah pemakaian, hex tujuan, alasan satu kata.

- [ ] **Step 5: Terapkan dan verifikasi**

Run: `python3 tools/normalize_css.py --mode color --root versi-murni && python3 tools/brand_audit.py --mode css --root versi-murni`
Expected: hex-outside-palette = 0.

- [ ] **Step 6: Uji visual** — buka kelima halaman utama dan pastikan badge status (Aman/Menipis/Habis), teks error, dan sidebar masih kontras.

- [ ] **Step 7: Commit**

```bash
git add versi-murni/assets/css tools/normalize_css.py tools/uji/test_normalize_color.py docs/superpowers/specs/color-map.txt
git commit -m "refactor(brand): semua hex dipetakan ke palet kanonik"
```

---

### Task 8: Normalisasi ukuran tipe

**Files:**
- Modify: `tools/normalize_css.py` (mode `type`)
- Modify: sembilan berkas CSS versi-murni
- Create: `docs/superpowers/specs/type-map.txt`
- Test: `tools/uji/test_normalize_type.py`

**Interfaces:**
- Consumes: skala tipe dari tokens.
- Produces: `normalize_css.map_font_size(px: float, scale: list[int]) -> int | None`; `None` berarti dibiarkan (selisih > 1 px atau 56/78).

- [ ] **Step 1: Tulis test yang gagal** — 23→24, 19→18, 17→18, 15→14, 21→None, 56→None, 78→None, 14→14.

- [ ] **Step 2: Jalankan, pastikan gagal**, lalu implementasi mode `type` dengan dry-run yang mencetak dua tabel: "diubah" dan "dibiarkan".

- [ ] **Step 3: Terapkan**

Run: `python3 tools/normalize_css.py --mode type --root versi-murni`
Expected: hanya nilai selisih ≤ 1 px berubah; tabel "dibiarkan" tersimpan.

- [ ] **Step 4: Verifikasi tidak ada layout geser** — buka dashboard, kasir, produk, bandingkan tinggi baris tabel dan tombol dengan versi sebelum perubahan (git stash sementara bila perlu).

- [ ] **Step 5: Commit**

```bash
git add versi-murni/assets/css tools/normalize_css.py tools/uji/test_normalize_type.py docs/superpowers/specs/type-map.txt
git commit -m "refactor(brand): ukuran tipe selisih <=1px dinormalisasi"
```

---

### Task 9: Dokumen brand guidelines

**Files:**
- Create: `docs/brand-guidelines.md`
- Create: `docs/Brand Guidelines - Brahamart.pdf` (hasil ekspor)
- Modify: `README.md`, `docs/design.md` (tautan ke guideline baru)

**Interfaces:**
- Consumes: semua task sebelumnya.
- Produces: dokumen rujukan yang memuat tabel palet, tipe, radius, logo, do/don't, dan bagian "Selisih yang disengaja" berisi isi `type-map.txt` bagian "dibiarkan".

- [ ] **Step 1: Tulis dokumen** dengan bagian: identitas brand, logo (aset, 3 ukuran, clear space, larangan, contoh salah), palet (swatch + nama token), tipografi (skala + contoh), radius & elevasi, komponen, aksesibilitas (kontras minimum, status tidak boleh warna saja), dan selisih yang disengaja.
- [ ] **Step 2: Ekspor PDF** memakai `pandoc` bila tersedia, jika tidak gunakan `python3 -m weasyprint` atau ekspor via browser. Catat metode yang dipakai di dokumen.
- [ ] **Step 3: Verifikasi** setiap angka di dokumen cocok dengan `brand/tokens.json` (skrip kecil membandingkan tabel markdown dengan JSON).
- [ ] **Step 4: Commit**

```bash
git add docs/brand-guidelines.md "docs/Brand Guidelines - Brahamart.pdf" README.md docs/design.md
git commit -m "docs(brand): brand guidelines + PDF"
```

---

### Task 10: Sapuan verifikasi akhir

**Files:**
- Modify: `docs/HANDOFF.md`, `docs/CONFORMANCE.md` (catatan status brand)

**Interfaces:**
- Consumes: semuanya.
- Produces: laporan verifikasi.

- [ ] **Step 1: Jalankan seluruh test**

Run: `python3 -m unittest discover -s tools/uji -p "test_*.py" -v`
Expected: semua PASS.

- [ ] **Step 2: Audit kedua varian**

Run: `python3 tools/brand_audit.py --mode css --root versi-murni` dan `--mode jsx --root versi-lanjutan`
Expected: exit 0. Bila masih ada temuan, perbaiki di task yang memiliki berkas itu, bukan di sini.

- [ ] **Step 3: Build React + bandingkan visual**

Run: `cd versi-lanjutan && npx vite build && npx vite preview`, lalu bandingkan lima halaman dengan versi-murni.
Expected: identik pada logo, warna, radius, tipe.

- [ ] **Step 4: Catat status di docs** (`HANDOFF.md` bagian brand, `CONFORMANCE.md` butir tautan Figma) dan simpan `git diff --stat` terakhir ke laporan.

- [ ] **Step 5: Commit**

```bash
git add docs
git commit -m "docs: status brand guidelines dan paritas varian"
```
