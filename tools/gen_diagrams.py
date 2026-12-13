"""Hasilkan diagram UML untuk SRS sebagai SVG mandiri.

    python3 tools/gen_diagrams.py            # tulis ke docs/diagrams/*.svg

Semua diagram digambar dari data di berkas ini, bukan tangan, supaya bisa
diperbarui bersama SRS tanpa alat tambahan (tanpa PlantUML/Mermaid).
"""
from __future__ import annotations

import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "docs/diagrams")

FONT = "Inter, 'Segoe UI', system-ui, sans-serif"
MONO = "'JetBrains Mono', Consolas, monospace"

# Palet mengikuti brand/tokens.json
INK = "#1E293B"
MUTED = "#64748B"
LINE = "#334155"
BORDER = "#CBD5E1"
SURFACE = "#FFFFFF"
PAGE = "#F8FAFC"
INDIGO = "#4F46E5"
INDIGO_DARK = "#312E81"
TINT = "#EEF2FF"
GREEN = "#15803D"
AMBER = "#B45309"


def esc(t: str) -> str:
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


class Svg:
    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title = w, h, title
        self.parts: list[str] = []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def rect(self, x, y, w, h, fill=SURFACE, stroke=BORDER, r=0, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, t, size=13, weight=400, fill=INK, anchor="start", family=None, opacity=None):
        fam = family or FONT
        op = f' opacity="{opacity}"' if opacity else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{op}>{esc(t)}</text>')

    def lines(self, x, y, rows, size=12, lh=16, weight=400, fill=INK, anchor="start"):
        for i, t in enumerate(rows):
            self.text(x, y + i * lh, t, size=size, weight=weight, fill=fill, anchor=anchor)

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=1.4, dash=None, arrow=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        marker = ' marker-end="url(#arrow)"' if arrow else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{d}{marker}/>')

    def path(self, d, stroke=LINE, sw=1.4, fill="none", dash=None, arrow=False):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        marker = ' marker-end="url(#arrow)"' if arrow else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{marker}/>')

    def ellipse(self, cx, cy, rx, ry, fill=TINT, stroke=INDIGO, sw=1.3):
        self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"/>')

    def diamond(self, cx, cy, w, h, fill=SURFACE, stroke=LINE):
        self.add(f'<polygon points="{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')

    def circle(self, cx, cy, r, fill=INK):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')

    def actor(self, cx, cy, label):
        self.circle(cx, cy - 26, 9)
        self.line(cx, cy - 17, cx, cy + 10)
        self.line(cx - 15, cy - 6, cx + 15, cy - 6)
        self.line(cx, cy + 10, cx - 12, cy + 30)
        self.line(cx, cy + 10, cx + 12, cy + 30)
        self.text(cx, cy + 50, label, size=13, weight=600, anchor="middle")

    def render(self, subtitle: str = "") -> str:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}">'
                f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
                f'markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="{PAGE}"/>')
        title = (f'<text x="32" y="44" font-family="{FONT}" font-size="20" font-weight="700" '
                 f'fill="{INK}">{esc(self.title)}</text>')
        sub = (f'<text x="32" y="66" font-family="{FONT}" font-size="12" fill="{MUTED}">'
               f'{esc(subtitle)}</text>') if subtitle else ""
        return head + title + sub + "".join(self.parts) + "</svg>"


# ---------------------------------------------------------------- use case
UC_KASIR = ["Login", "Lihat Stok", "Riwayat Transaksi Sendiri", "Ubah Profil dan Password",
            "Buat Transaksi"]
UC_INCLUDE = ["Beri Diskon", "Pilih Metode Pembayaran", "Cetak Struk"]
UC_ADMIN = ["Kelola Barang dan Kategori", "Sesuaikan Stok", "Void Transaksi",
            "Lihat Laporan Penjualan", "Ekspor Laporan", "Kelola Pengguna",
            "Atur Pengaturan", "Lihat Dashboard"]


def use_case() -> Svg:
    w, h = 1040, 720
    s = Svg(w, h, "Use Case Diagram — Sistem Kasir Minimarket")
    bx, by, bw, bh = 250, 96, 560, 588
    s.rect(bx, by, bw, bh, fill=SURFACE, r=10)
    s.text(bx + bw / 2, by + 22, "Sistem Kasir Minimarket", size=12, weight=600, fill=MUTED, anchor="middle")
    s.actor(120, 210, "Kasir")
    s.actor(120, 470, "Admin")
    s.text(120, 545, "Admin mewarisi seluruh use case Kasir", size=10.5, fill=MUTED, anchor="middle")

    row, top = 52, 150
    for i, name in enumerate(UC_KASIR):
        cy = top + i * row
        s.ellipse(bx + 150, cy, 118, 20)
        s.text(bx + 150, cy + 4, name, size=11.5, anchor="middle")
        s.line(140, 210, bx + 32, cy)
    for i, name in enumerate(UC_ADMIN):
        cy = top + i * row
        s.ellipse(bx + 420, cy, 128, 20)
        s.text(bx + 420, cy + 4, name, size=11.5, anchor="middle")
        s.line(140, 470, bx + 292, cy)

    # baris <<include>> di bawah, di luar kolom use case mana pun
    inc_y = 620
    inc_x = [bx + 150, bx + 330, bx + 505]
    for x, name in zip(inc_x, UC_INCLUDE):
        s.ellipse(x, inc_y, 88, 19, fill=SURFACE, stroke=MUTED)
        s.text(x, inc_y + 4, name, size=10.5, anchor="middle", fill=MUTED)
    # Buat Transaksi adalah entri terakhir kolom Kasir -> panah turun bersih
    s.line(bx + 150, top + 4 * row + 20, bx + 150, inc_y - 19, stroke=MUTED, dash="5 4", arrow=True)
    s.text(bx + 158, inc_y - 34, "<<include>>", size=10, fill=MUTED)
    for x in inc_x[:-1]:
        s.line(x + 88, inc_y, x + 92 + 36, inc_y, stroke=MUTED, dash="4 3", arrow=True)
    return s


# ---------------------------------------------------------------- class
CLASSES = [
    ("User", ["+ id: uuid", "+ nama: string", "+ username: string", "+ role: admin / kasir",
              "+ is_active: bool", "+ last_login: datetime"]),
    ("Category", ["+ id: uuid", "+ nama_kategori: string"]),
    ("Product", ["+ id: uuid", "+ kode: string", "+ nama: string", "+ harga_beli: int",
                 "+ harga_jual: int", "+ stok: int", "+ stok_minimum: int", "+ is_active: bool"]),
    ("Cart", ["+ items: List<CartItem>", "+ addItem()", "+ removeItem()", "+ subtotal(): int"]),
    ("Transaction", ["+ id: uuid", "+ nomor_transaksi: string", "+ tanggal: datetime",
                     "+ subtotal / diskon / pajak: int", "+ total: int", "+ metode: string",
                     "+ status: selesai / dibatalkan"]),
    ("TransactionItem", ["+ id: uuid", "+ nama_produk: string", "+ harga: int", "+ qty: int",
                         "+ diskon: int", "+ subtotal: int"]),
    ("StockMovement", ["+ id: uuid", "+ tipe: string", "+ jumlah: int", "+ stok_sebelum: int",
                       "+ stok_sesudah: int", "+ alasan: string"]),
    ("Setting", ["+ key: string", "+ value: string"]),
]


def class_diagram() -> Svg:
    w, h = 1160, 860
    s = Svg(w, h, "Class Diagram — Model Domain")
    pos = {
        "User": (60, 110), "Category": (60, 300), "Product": (60, 480),
        "Cart": (420, 110), "Transaction": (420, 320), "TransactionItem": (420, 560),
        "Setting": (860, 110), "StockMovement": (860, 560),
    }
    box = {}
    for name, attrs in CLASSES:
        x, y = pos[name]
        bw = 300
        bh = 34 + len(attrs) * 17 + 10
        s.rect(x, y, bw, bh, r=8)
        s.add(f'<rect x="{x}" y="{y}" width="{bw}" height="30" rx="8" fill="{TINT}" stroke="{BORDER}"/>')
        s.text(x + bw / 2, y + 20, name, size=12.5, weight=700, anchor="middle", fill=INDIGO_DARK)
        s.lines(x + 12, y + 48, attrs, size=11, lh=17)
        box[name] = (x, y, bw, bh)

    def route(points, dashed=False, diamond_at=None):
        d = f"M {points[0][0]} {points[0][1]}"
        for (x, y) in points[1:]:
            d += f" L {x} {y}"
        s.path(d, dash="5 4" if dashed else None, arrow=diamond_at is None)
        if diamond_at:
            x, y = diamond_at
            s.add(f'<polygon points="{x},{y-8} {x+16},{y} {x},{y+8} {x-16},{y}" '
                  f'fill="{SURFACE}" stroke="{LINE}" stroke-width="1.3"/>')

    # Category 1 -- 0..* Product (kolom sama)
    route([(210, 366), (210, 480)])
    s.text(216, 430, "1 .. 0..*", size=10.5, fill=MUTED)
    # User 1 -- 0..* Transaction
    route([(360, 190), (386, 190), (386, 400), (420, 400)])
    s.text(392, 300, "1 .. 0..*", size=10.5, fill=MUTED)
    # Product 1 -- 0..* TransactionItem
    route([(360, 560), (390, 560), (390, 640), (420, 640)])
    s.text(396, 604, "1 .. 0..*", size=10.5, fill=MUTED)
    # Transaction 1 -- 1..* TransactionItem (komposisi)
    route([(570, 500), (570, 560)], diamond_at=(570, 500))
    s.text(576, 536, "1 .. 1..*", size=10.5, fill=MUTED)
    # Cart -- Transaction (checkout, dashed)
    route([(570, 210), (570, 320)], dashed=True)
    s.text(576, 268, "<<checkout>>", size=10.5, fill=MUTED)
    # Transaction -- StockMovement (dashed)
    route([(720, 380), (800, 380), (800, 620), (860, 620)], dashed=True)
    s.text(806, 520, "<<derive>>", size=10.5, fill=MUTED)
    # Product -- StockMovement (jalur bawah, tidak menembus kotak)
    route([(210, 700), (210, 810), (1010, 810), (1010, 720)])
    s.text(520, 826, "1 .. 0..*", size=10.5, fill=MUTED)

    s.text(60, h - 14, "Belah ketupat = komposisi (Transaction memiliki TransactionItem). "
                       "Garis putus-putus = ketergantungan. Cart menjadi Transaction saat checkout.",
           size=10.5, fill=MUTED)
    return s


# ---------------------------------------------------------------- aktivitas
def activity(title, steps, subtitle):
    """steps: list of (kind, text) dengan kind start|end|action|decision|yes|no|note."""
    w = 900
    row = 74
    h = 150 + len(steps) * row
    s = Svg(w, h, title)
    cx = 340
    y = 110
    prev_yes = None
    for kind, text in steps:
        if kind == "start":
            s.circle(cx, y, 13)
            s.text(cx, y + 34, text, size=11.5, fill=MUTED, anchor="middle")
        elif kind == "end":
            s.circle(cx, y, 14, fill=SURFACE)
            s.circle(cx, y, 10)
            s.text(cx, y + 34, text, size=11.5, fill=MUTED, anchor="middle")
        elif kind == "decision":
            s.diamond(cx, y, 190, 62)
            s.text(cx, y + 4, text, size=11.5, anchor="middle")
        elif kind in ("action", "note"):
            bw, bh = 340, 46
            s.rect(cx - bw / 2, y - bh / 2, bw, bh, r=12)
            s.text(cx, y + 4, text, size=11.5, anchor="middle")
        elif kind in ("yes", "no"):
            # cabang: label + kotak kecil di kanan
            bx = cx + 250
            s.rect(bx, y - 20, 250, 40, r=10, fill=SURFACE, stroke=BORDER, dash="4 4")
            s.lines(bx + 12, y - 2, text.split("|"), size=10.5, lh=14, fill=MUTED)
            s.path(f"M {cx+95} {y} H {bx}", stroke=LINE, arrow=True)
            s.text(cx + 130, y - 8, "tidak" if kind == "no" else "ya", size=10.5, fill=MUTED)
        if prev_yes is not None:
            s.line(cx, prev_yes, cx, y - (13 if kind == "start" else 23 if kind != "decision" else 31),
                   arrow=True)
        prev_yes = y + (24 if kind in ("action", "note") else 13 if kind == "start" else 14 if kind == "end" else 31)
        y += row
    return s


FLOWS = {
 "activity-login": ("Activity Diagram — Login", "Alur autentikasi dan pengalihan peran", [
    ("start", "Mulai"),
    ("action", "Buka halaman login"),
    ("action", "Isi username dan password"),
    ("decision", "Kredensial valid\ndan akun aktif?"),
    ("no", "Pesan error ditampilkan|tanpa membuka sesi"),
    ("action", "Buat sesi dan simpan peran"),
    ("decision", "Peran admin?"),
    ("yes", "Arahkan ke dashboard admin"),
    ("action", "Arahkan ke layar kasir"),
    ("end", "Selesai"),
 ]),
 "activity-transaksi": ("Activity Diagram — Transaksi Kasir", "Dari pencarian produk sampai struk", [
    ("start", "Mulai"),
    ("action", "Cari atau scan produk"),
    ("decision", "Produk ditemukan?"),
    ("no", "Tampilkan pesan|produk tidak ada"),
    ("action", "Tambah item ke keranjang"),
    ("decision", "Ada item lain?"),
    ("yes", "Ulangi pencarian"),
    ("action", "Hitung subtotal, diskon, pajak, total"),
    ("decision", "Metode tunai?"),
    ("yes", "Input uang diterima"),
    ("decision", "Uang cukup?"),
    ("no", "Tolak pembayaran|total tetap"),
    ("action", "Hitung kembalian"),
    ("action", "Simpan transaksi dan item"),
    ("action", "Kurangi stok dan catat mutasi"),
    ("action", "Tampilkan struk"),
    ("end", "Selesai"),
 ]),
 "activity-stok": ("Activity Diagram — Penyesuaian Stok", "Tambah, kurangi, dan koreksi stok", [
    ("start", "Mulai"),
    ("action", "Buka halaman stok"),
    ("action", "Pilih produk"),
    ("action", "Pilih jenis penyesuaian"),
    ("action", "Isi jumlah dan alasan"),
    ("decision", "Jumlah valid dan\nalasan terisi?"),
    ("no", "Tampilkan validasi|form tidak dikirim"),
    ("action", "Perbarui stok produk"),
    ("action", "Catat mutasi stok"),
    ("action", "Tampilkan konfirmasi"),
    ("end", "Selesai"),
 ]),
 "activity-laporan": ("Activity Diagram — Laporan Penjualan", "Ringkasan, filter, dan ekspor", [
    ("start", "Mulai"),
    ("action", "Buka halaman laporan"),
    ("action", "Pilih rentang tanggal"),
    ("decision", "Rentang valid?"),
    ("no", "Pesan: tanggal akhir|harus setelah awal"),
    ("action", "Ambil transaksi selesai pada rentang"),
    ("decision", "Ada transaksi?"),
    ("no", "Tampilkan state kosong"),
    ("action", "Tampilkan ringkasan dan tabel"),
    ("decision", "Ekspor?"),
    ("yes", "Hasilkan berkas CSV atau PDF"),
    ("end", "Selesai"),
 ]),
}


# ---------------------------------------------------------------- sequence
def sequence() -> Svg:
    actors = ["Kasir", "Layar Kasir", "Cart", "Penyimpanan", "Stok"]
    xs = [90, 300, 520, 740, 950]
    msgs = [
        (0, 1, "cari produk (kode/nama)", False),
        (1, 3, "baca produk", False),
        (3, 1, "daftar produk", True),
        (0, 2, "tambah item", False),
        (2, 2, "hitung subtotal", False),
        (0, 1, "tekan bayar", False),
        (1, 2, "ambil total", False),
        (2, 1, "total, kembalian", True),
        (1, 3, "simpan transaksi + item", False),
        (3, 4, "kurangi stok + mutasi", False),
        (4, 1, "stok terbaru", True),
        (1, 0, "tampilkan struk", True),
    ]
    w = 1080
    h = 200 + len(msgs) * 42
    s = Svg(w, h, "Sequence Diagram — Transaksi Kasir")
    for i, name in enumerate(actors):
        x = xs[i]
        if i == 0:
            s.actor(x, 132, name)
        else:
            s.rect(x - 62, 96, 124, 40, r=8, fill=TINT, stroke=INDIGO)
            s.text(x, 121, name, size=12, weight=600, anchor="middle", fill=INDIGO_DARK)
        s.line(x, 150, x, h - 40, stroke=BORDER, dash="6 6")
    y = 200
    for a, b, label, ret in msgs:
        x1, x2 = xs[a], xs[b]
        if a == b:
            s.path(f"M {x1} {y-6} C {x1+70} {y-30}, {x1+70} {y+20}, {x1+6} {y+8}", arrow=True)
            s.text(x1 + 20, y - 12, label, size=11, fill=INK)
        else:
            s.line(x1, y, x2, y, dash="5 4" if ret else None, arrow=True)
            s.text((x1 + x2) / 2, y - 7, label, size=11, anchor="middle",
                   fill=MUTED if ret else INK)
        y += 42
    return s



# ---------------------------------------------------------------- ERD
TABLES = [
    ("users", ["id  PK", "nama", "username  UQ", "role", "is_active", "last_login"]),
    ("categories", ["id  PK", "nama_kategori  UQ"]),
    ("products", ["id  PK", "kode  UQ", "nama", "category_id  FK", "harga_beli", "harga_jual",
                  "stok", "stok_minimum", "is_active"]),
    ("transactions", ["id  PK", "nomor_transaksi  UQ", "tanggal", "user_id  FK", "subtotal",
                      "diskon", "pajak", "total", "metode_pembayaran", "status"]),
    ("transaction_items", ["id  PK", "transaction_id  FK", "product_id  FK", "nama_produk",
                           "harga", "qty", "subtotal"]),
    ("stock_movements", ["id  PK", "product_id  FK", "tipe", "jumlah", "stok_sebelum",
                         "stok_sesudah", "user_id  FK", "alasan"]),
    ("settings", ["key  PK", "value"]),
]


def erd() -> Svg:
    w, h = 1220, 820
    s = Svg(w, h, "Entity Relationship Diagram — 7 Tabel")
    pos = {"users": (60, 110), "transactions": (420, 110), "transaction_items": (780, 110),
           "categories": (60, 360), "products": (420, 360), "stock_movements": (780, 360),
           "settings": (60, 620)}
    box = {}
    for name, cols in TABLES:
        x, y = pos[name]
        bw, bh = 300, 32 + len(cols) * 16 + 8
        s.rect(x, y, bw, bh, r=6)
        s.add(f'<rect x="{x}" y="{y}" width="{bw}" height="28" rx="6" fill="{INDIGO_DARK}" stroke="{INDIGO_DARK}"/>')
        s.text(x + 10, y + 19, name, size=12, weight=700, fill="#FFFFFF", family=MONO)
        for i, c in enumerate(cols):
            s.text(x + 10, y + 46 + i * 16, c, size=10.5, family=MONO,
                   fill=MUTED if ("PK" in c or "FK" in c) else INK)
        box[name] = (x, y, bw, bh)

    def route(points, label, lx, ly):
        d = f"M {points[0][0]} {points[0][1]}" + "".join(f" L {x} {y}" for x, y in points[1:])
        s.path(d, arrow=True)
        s.text(lx, ly, label, size=10.5, fill=MUTED)

    # users 1 : N transactions (baris atas)
    route([(360, 178), (390, 178), (390, 210), (420, 210)], "1 : N", 366, 172)
    # transactions 1 : N transaction_items
    route([(720, 210), (750, 210), (750, 186), (780, 186)], "1 : N", 726, 204)
    # categories 1 : N products
    route([(360, 396), (390, 396), (390, 452), (420, 452)], "1 : N", 366, 390)
    # products 1 : N stock_movements
    route([(720, 430), (780, 430)], "1 : N", 736, 424)

    s.text(60, h - 46, "Relasi yang digambar: users→transactions, transactions→transaction_items, "
                       "categories→products, products→stock_movements.",
           size=10.5, fill=MUTED)
    s.text(60, h - 28, "Kunci asing lain (tidak digambar agar tidak menyilang): "
                       "transaction_items.product_id → products.id, stock_movements.user_id → users.id.",
           size=10.5, fill=MUTED)
    s.text(60, h - 10, "PK = primary key, FK = foreign key, UQ = unik. settings berdiri sendiri (key-value).",
           size=10.5, fill=MUTED)
    return s


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    made = []
    def write(name, svg, sub=""):
        path = os.path.join(OUT, name + ".svg")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg.render(sub))
        made.append((name, os.path.getsize(path)))

    write("use-case", use_case(), "2 aktor (Admin mewarisi Kasir), 13 use case utama + 3 <<include>>")
    write("class-diagram", class_diagram(), "8 class domain, relasi dan multiplisitas")
    write("erd", erd(), "7 tabel, kunci primer dan asing")
    for key, (title, sub, steps) in FLOWS.items():
        write(key, activity(title, steps, sub), sub)
    write("sequence-transaksi", sequence(), "pesan berurutan untuk satu transaksi")
    for name, size in made:
        print(f"{name}.svg\t{size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
