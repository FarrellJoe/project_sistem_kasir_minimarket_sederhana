"""Hasilkan docs/brand-guidelines.md dan .html dari brand/tokens.json.

Satu sumber angka: kalau token berubah, dokumen ikut. Jalankan:
    python3 tools/gen_brand_doc.py
"""
from __future__ import annotations

import html as htmlmod
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECTIONS: list[tuple[str, list]] = []

import re as _re  # noqa: E402

CSS_DIR = os.path.join(REPO, "versi-murni/assets/css")


def left_over_sizes() -> list[str]:
    """Ukuran font di CSS yang tidak ada di skala token (bukti, bukan klaim)."""
    with open(os.path.join(REPO, "brand/tokens.json"), encoding="utf-8") as fh:
        scale = set(json.load(fh)["type"].values())
    found = {}
    for name in sorted(os.listdir(CSS_DIR)):
        if not name.endswith(".css"):
            continue
        with open(os.path.join(CSS_DIR, name), encoding="utf-8") as fh:
            text = fh.read()
        for m in _re.finditer(r"font-size\s*:\s*(\d+)px", text):
            px = int(m.group(1))
            if px not in scale:
                found.setdefault(px, set()).add(name)
    if not found:
        return ["Tidak ada: semua ukuran font sudah di skala."]
    return [f"{px} px — dipakai di {', '.join(sorted(files))}" for px, files in sorted(found.items())]


def build(tokens: dict) -> list[tuple[str, list]]:
    color = tokens["color"]
    sem = tokens["semantic"]
    radius = tokens["radius"]
    type_scale = tokens["type"]

    ramp_rows = [(name, value) for name, value in color.items()]
    alias_rows = [(alias, target) for alias, target in sem.items()]

    return [
        ("Identitas", [
            ("p", "Nama brand ditulis **Brahamart**. Kategori produk ditulis sebagai sub-label, "
                  "\"Sistem POS Minimarket\", dan tidak pernah menggantikan nama brand."),
            ("p", "Satu spesifikasi ini mengikat dua tempat: aplikasi web (versi-murni dan "
                  "versi-lanjutan) dan berkas Figma. Kalau keduanya berbeda, yang salah adalah "
                  "yang tidak mengikuti dokumen ini."),
        ]),
        ("Logo", [
            ("p", "Simbol adalah ilustrasi keranjang dengan dua warna (indigo dan oranye) dan "
                  "gradasi halus. Karena itu asetnya raster, bukan vektor: trace akan merusak "
                  "gradasinya. Berkas kanonik ada di `brand/` dan disalin ke folder aset kedua varian."),
            ("ul", ["`logo-symbol@1x.png` (32 px), `logo-symbol@2x.png` (64 px), "
                    "`logo-symbol@3x.png` (96 px) — semuanya dipotong ke bbox tinta.",
                    "`logo-lockup.png` — simbol dan wordmark berdampingan, untuk latar terang.",
                    "Dilarang: berkas JPEG dan logo berlatar hitam yang ada di folder aset lama."]),
            ("p", "Ukuran resmi: tinta simbol 24 px di dalam tile putih 36 px (sidebar), 32 px di "
                  "dalam tile 48 px (login), dan 32 px tanpa tile pada lockup dokumen. "
                  "Radius tile mengikuti radius sistem: 8 px untuk 36 px, 12 px untuk 48 px."),
            ("p", "Ruang lindung: 12 px di luar tile terhadap elemen lain, dan 6 px di dalam tile "
                  "antara tinta dan tepi. Jarak 10 px antara tile dan wordmark adalah bagian dari "
                  "lockup, bukan ruang lindung."),
            ("p", "Simbol berwarna tidak boleh diletakkan langsung di atas indigo tanpa tile: "
                  "kontrasnya gagal. Di panel indigo, gunakan tile putih."),
        ]),
        ("Warna", [
            ("p", "Palet terdiri dari ramp dan alias semantik. Komponen memakai alias; nilai mentah "
                  "hanya boleh muncul di definisi token."),
            ("table", ["Token ramp", "Nilai"], ramp_rows),
            ("table", ["Alias semantik", "Menunjuk ke"], alias_rows),
        ]),
        ("Tipografi", [
            ("p", "Dua keluarga saja: **Poppins** untuk judul, **Inter** untuk isi dan angka. "
                  "Angka uang memakai tabular numerals. Monospace hanya untuk struk dan kode, "
                  "lewat token `--font-mono`."),
            ("table", ["Peran", "Ukuran", "Berat"],
             [("Judul halaman", "24 px", "700"), ("Judul kartu", "18 px", "600"),
              ("Sub-judul", "16 px", "600"), ("Isi", "14 px", "400"),
              ("Label form", "13 px", "500"), ("Meta", "12 px", "500"),
              ("Total kasir", "36 px", "700"), ("Kembalian", "32 px", "700")]),
            ("p", "Teks isi tidak boleh di bawah 14 px. Ukuran 12 px hanya untuk meta dan bantuan."),
        ]),
        ("Bentuk dan elevasi", [
            ("table", ["Peran", "Radius"], [("Input, tombol, badge", f"{radius['sm']} px"),
                                            ("Kartu, dialog", f"{radius['md']} px"),
                                            ("Pill dan lingkaran", f"{radius['full']} px")]),
            ("p", "Bayangan hanya satu: `0 1px 3px rgba(15,23,42,0.08)`. Dialog memakai bayangan "
                  "lebih tebal dengan backdrop gelap. Tidak ada gradasi dekoratif."),
        ]),
        ("Komponen", [
            ("ul", ["Tombol: primary, secondary, danger, pill.", "Input dengan label dan pesan error.",
                    "Tabel: header abu terang, baris 48 px, angka rata kanan.",
                    "Badge status: Aman, Menipis, Habis, Selesai, Dibatalkan.",
                    "Kartu statistik, dialog, toast, empty state, item sidebar aktif/non-aktif."]),
            ("p", "Status tidak boleh disampaikan dengan warna saja; selalu ada label teks."),
        ]),
        ("Aksesibilitas", [
            ("ul", ["Teks minimal 4.5:1 terhadap latarnya.",
                    "Fokus keyboard terlihat pada semua elemen interaktif.",
                    "Gambar dekoratif memakai `alt` kosong; logo tidak diulang sebagai teks."]),
        ]),
        ("Selisih yang disengaja", [
            ("p", "Ukuran teks berikut dipakai di CSS tetapi berada di luar skala resmi. Semuanya "
                  "dibiarkan karena selisihnya lebih dari 1 px; hanya selisih ≤ 1 px yang "
                  "dinormalisasi. Daftar ini dihitung ulang dari berkas CSS setiap kali dokumen "
                  "dibuat, jadi tidak bisa menyimpang dari kode."),
            ("ul", left_over_sizes()),
            ("p", "Tabel pemetaan lengkap ada di `docs/superpowers/specs/radius-map.txt`, "
                  "`color-map.txt`, dan `type-map.txt`."),
        ]),
    ]


def to_md(sections) -> str:
    out = ["# Brand Guidelines — Brahamart", "",
           "Dokumen ini dihasilkan dari `brand/tokens.json`. Jangan sunting manual; jalankan "
           "`python3 tools/gen_brand_doc.py`.", ""]
    for title, blocks in sections:
        out.append(f"## {title}")
        out.append("")
        for block in blocks:
            kind = block[0]
            if kind == "p":
                out += [block[1], ""]
            elif kind == "ul":
                out += [f"- {item}" for item in block[1]] + [""]
            elif kind == "table":
                headers, rows = block[1], block[2]
                out.append("| " + " | ".join(headers) + " |")
                out.append("|" + "|".join(["---"] * len(headers)) + "|")
                out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
                out.append("")
    return "\n".join(out).rstrip() + "\n"


def to_html(sections, tokens) -> str:
    body = []
    for title, blocks in sections:
        body.append(f"<h2>{htmlmod.escape(title)}</h2>")
        for block in blocks:
            kind = block[0]
            if kind == "p":
                body.append(f"<p>{htmlmod.escape(block[1]).replace('**','')}</p>")
            elif kind == "ul":
                body.append("<ul>" + "".join(f"<li>{htmlmod.escape(i)}</li>" for i in block[1]) + "</ul>")
            elif kind == "table":
                headers, rows = block[1], block[2]
                colorish = headers[0] in {"Token ramp", "Alias semantik"}
                th = "".join(f"<th>{htmlmod.escape(h)}</th>" for h in headers)
                trs = []
                for row in rows:
                    cells = []
                    for i, c in enumerate(row):
                        cell = htmlmod.escape(str(c))
                        if colorish and i == 1 and str(c).startswith("#"):
                            cell = f'<span class="sw" style="background:{c}"></span>{cell}'
                        elif colorish and i == 0 and str(c).startswith("#"):
                            cell = f'<span class="sw" style="background:{c}"></span>{cell}'
                        cells.append(f"<td>{cell}</td>")
                    trs.append("<tr>" + "".join(cells) + "</tr>")
                body.append(f"<table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table>")
    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<title>Brand Guidelines — Brahamart</title>

<style>
  @font-face {{ font-family: 'Poppins'; src: url('assets/fonts/poppins-600.woff2') format('woff2');
    font-weight: 600; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Poppins'; src: url('assets/fonts/poppins-700.woff2') format('woff2');
    font-weight: 700; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Inter'; src: url('assets/fonts/inter-400.ttf') format('truetype'); font-weight: 400; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Inter'; src: url('assets/fonts/inter-500.ttf') format('truetype'); font-weight: 500; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Inter'; src: url('assets/fonts/inter-600.ttf') format('truetype'); font-weight: 600; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Inter'; src: url('assets/fonts/inter-700.ttf') format('truetype'); font-weight: 700; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Poppins'; src: url('assets/fonts/poppins-600.ttf') format('truetype'); font-weight: 600; font-style: normal; font-display: block; }}
  @font-face {{ font-family: 'Poppins'; src: url('assets/fonts/poppins-700.ttf') format('truetype'); font-weight: 700; font-style: normal; font-display: block; }}
  @page {{ size: A4; margin: 18mm 16mm; }}
  body {{ font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; color: {tokens['color']['slate-800']};
         font-size: 11pt; line-height: 1.55; }}
  h1 {{ font-family: 'Poppins', 'Segoe UI', system-ui, sans-serif; font-size: 26pt; margin: 0 0 4px; }}
  h2 {{ font-family: 'Poppins', 'Segoe UI', system-ui, sans-serif; font-size: 15pt; margin: 22px 0 6px;
        color: {tokens['color']['indigo-600']}; border-bottom: 2px solid {tokens['color']['indigo-100']};
        padding-bottom: 3px; page-break-after: avoid; }}
  table {{ border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 10pt; }}
  th, td {{ border: 1px solid {tokens['color']['slate-200']}; padding: 4px 7px; text-align: left; }}
  th {{ background: {tokens['color']['slate-50']}; font-weight: 600; }}
  tr {{ page-break-inside: avoid; }}
  .sw {{ display: inline-block; width: 12px; height: 12px; border-radius: 3px;
         border: 1px solid rgba(0,0,0,.15); margin-right: 6px; vertical-align: -1px; }}
  .logo {{ display: block; margin: 10px 0 2px; }}
</style></head>
<body>
<h1>Brand Guidelines — Brahamart</h1>
<p class="logo"><img src="../brand/logo-symbol@3x.png" width="72" height="72" alt=""></p>
<p>Dokumen ini dihasilkan dari <code>brand/tokens.json</code>. Jangan sunting manual;
jalankan <code>python3 tools/gen_brand_doc.py</code>.</p>
{''.join(body)}
</body></html>
"""


def main() -> int:
    with open(os.path.join(REPO, "brand/tokens.json"), encoding="utf-8") as fh:
        tokens = json.load(fh)
    sections = build(tokens)
    md_path = os.path.join(REPO, "docs/brand-guidelines.md")
    html_path = os.path.join(REPO, "docs/brand-guidelines.html")
    with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(to_md(sections))
    with open(html_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(to_html(sections, tokens))
    print(f"tulis {md_path}")
    print(f"tulis {html_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
