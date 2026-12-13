# Brand Guidelines — Brahamart

Dokumen ini dihasilkan dari `brand/tokens.json`. Jangan sunting manual; jalankan `python3 tools/gen_brand_doc.py`.

## Identitas

Nama brand ditulis **Brahamart**. Kategori produk ditulis sebagai sub-label, "Sistem POS Minimarket", dan tidak pernah menggantikan nama brand.

Satu spesifikasi ini mengikat dua tempat: aplikasi web (versi-murni dan versi-lanjutan) dan berkas Figma. Kalau keduanya berbeda, yang salah adalah yang tidak mengikuti dokumen ini.

## Logo

Simbol adalah ilustrasi keranjang dengan dua warna (indigo dan oranye) dan gradasi halus. Karena itu asetnya raster, bukan vektor: trace akan merusak gradasinya. Berkas kanonik ada di `brand/` dan disalin ke folder aset kedua varian.

- `logo-symbol@1x.png` (32 px), `logo-symbol@2x.png` (64 px), `logo-symbol@3x.png` (96 px) — semuanya dipotong ke bbox tinta.
- `logo-lockup.png` — simbol dan wordmark berdampingan, untuk latar terang.
- Dilarang: berkas JPEG dan logo berlatar hitam yang ada di folder aset lama.

Ukuran resmi: tinta simbol 24 px di dalam tile putih 36 px (sidebar), 32 px di dalam tile 48 px (login), dan 32 px tanpa tile pada lockup dokumen. Radius tile mengikuti radius sistem: 8 px untuk 36 px, 12 px untuk 48 px.

Ruang lindung: 12 px di luar tile terhadap elemen lain, dan 6 px di dalam tile antara tinta dan tepi. Jarak 10 px antara tile dan wordmark adalah bagian dari lockup, bukan ruang lindung.

Simbol berwarna tidak boleh diletakkan langsung di atas indigo tanpa tile: kontrasnya gagal. Di panel indigo, gunakan tile putih.

## Warna

Palet terdiri dari ramp dan alias semantik. Komponen memakai alias; nilai mentah hanya boleh muncul di definisi token.

| Token ramp | Nilai |
|---|---|
| slate-50 | #F8FAFC |
| slate-100 | #F1F5F9 |
| slate-200 | #E2E8F0 |
| slate-300 | #CBD5E1 |
| slate-400 | #94A3B8 |
| slate-500 | #64748B |
| slate-600 | #475569 |
| slate-700 | #334155 |
| slate-800 | #1E293B |
| slate-900 | #0F172A |
| indigo-50 | #EEF2FF |
| indigo-100 | #E0E7FF |
| indigo-200 | #C7D2FE |
| indigo-300 | #A5B4FC |
| indigo-500 | #4F46E5 |
| indigo-600 | #4338CA |
| indigo-700 | #3730A3 |
| indigo-800 | #312E81 |
| green-50 | #F0FDF4 |
| green-100 | #DCFCE7 |
| green-200 | #BBF7D0 |
| green-500 | #22C55E |
| green-600 | #16A34A |
| green-700 | #15803D |
| green-800 | #166534 |
| amber-50 | #FFFBEB |
| amber-100 | #FEF3C7 |
| amber-200 | #FDE68A |
| amber-500 | #F59E0B |
| amber-600 | #D97706 |
| amber-700 | #B45309 |
| amber-800 | #A34100 |
| amber-900 | #78350F |
| red-50 | #FEF2F2 |
| red-100 | #FEE2E2 |
| red-500 | #EF4444 |
| red-700 | #B91C1C |
| red-800 | #C81E1E |
| blue-50 | #EFF6FF |
| blue-100 | #DBEAFE |
| blue-500 | #3B82F6 |
| blue-700 | #1E40AF |

| Alias semantik | Menunjuk ke |
|---|---|
| surface | #FFFFFF |
| surface-page | slate-50 |
| surface-muted | slate-100 |
| border | slate-200 |
| text-primary | slate-800 |
| text-secondary | slate-500 |
| text-on-dark | indigo-200 |
| primary | indigo-500 |
| primary-hover | indigo-600 |
| sidebar | indigo-800 |
| success | green-500 |
| success-text | green-700 |
| success-bg | green-50 |
| warning | amber-500 |
| warning-text | amber-800 |
| warning-bg | amber-50 |
| danger | red-500 |
| danger-text | red-700 |
| danger-bg | red-50 |
| info | blue-500 |
| info-text | blue-700 |
| info-bg | blue-50 |

## Tipografi

Dua keluarga saja: **Poppins** untuk judul, **Inter** untuk isi dan angka. Angka uang memakai tabular numerals. Monospace hanya untuk struk dan kode, lewat token `--font-mono`.

| Peran | Ukuran | Berat |
|---|---|---|
| Judul halaman | 24 px | 700 |
| Judul kartu | 18 px | 600 |
| Sub-judul | 16 px | 600 |
| Isi | 14 px | 400 |
| Label form | 13 px | 500 |
| Meta | 12 px | 500 |
| Total kasir | 36 px | 700 |
| Kembalian | 32 px | 700 |

Teks isi tidak boleh di bawah 14 px. Ukuran 12 px hanya untuk meta dan bantuan.

## Bentuk dan elevasi

| Peran | Radius |
|---|---|
| Input, tombol, badge | 8 px |
| Kartu, dialog | 12 px |
| Pill dan lingkaran | 9999 px |

Bayangan hanya satu: `0 1px 3px rgba(15,23,42,0.08)`. Dialog memakai bayangan lebih tebal dengan backdrop gelap. Tidak ada gradasi dekoratif.

## Komponen

- Tombol: primary, secondary, danger, pill.
- Input dengan label dan pesan error.
- Tabel: header abu terang, baris 48 px, angka rata kanan.
- Badge status: Aman, Menipis, Habis, Selesai, Dibatalkan.
- Kartu statistik, dialog, toast, empty state, item sidebar aktif/non-aktif.

Status tidak boleh disampaikan dengan warna saja; selalu ada label teks.

## Aksesibilitas

- Teks minimal 4.5:1 terhadap latarnya.
- Fokus keyboard terlihat pada semua elemen interaktif.
- Gambar dekoratif memakai `alt` kosong; logo tidak diulang sebagai teks.

## Selisih yang disengaja

Ukuran teks berikut dipakai di CSS tetapi berada di luar skala resmi. Semuanya dibiarkan karena selisihnya lebih dari 1 px; hanya selisih ≤ 1 px yang dinormalisasi. Daftar ini dihitung ulang dari berkas CSS setiap kali dokumen dibuat, jadi tidak bisa menyimpang dari kode.

- 20 px — dipakai di dashboard.css, products.css, reports.css, transactions.css, users.css
- 21 px — dipakai di cashier.css, stock.css, transactions.css
- 22 px — dipakai di reports.css, stock.css, users.css
- 28 px — dipakai di cashier.css, products.css
- 29 px — dipakai di cashier.css
- 30 px — dipakai di products.css
- 56 px — dipakai di products.css
- 78 px — dipakai di products.css

Tabel pemetaan lengkap ada di `docs/superpowers/specs/radius-map.txt`, `color-map.txt`, dan `type-map.txt`.
