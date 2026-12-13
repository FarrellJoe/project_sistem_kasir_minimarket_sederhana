# Brand Guidelines & Paritas Figma–Web — Rancangan

Status: revisi 2, menunggu persetujuan sebelum implementasi.
Tanggal: 13 Desember 2026.
Berkas Figma: `a5UcThzgsCSLuMSkZ0hxHA` — "Sistem Kasir Minimarket POS".
Repositori: `D:\brahamart-kasir\brahamart-kasir` (versi-murni, versi-lanjutan).

## 1. Maksud dan alasan

Dosen menilai mockup Figma dan web tidak sinkron, khususnya ukuran dan layout logo. Audit
pada berkas asli (bukan dari screenshot) memastikan keluhan itu benar, dan penyebabnya lebih
dalam daripada angka ukuran: berkas Figma tidak punya satu pun style, komponen, atau
interaksi prototipe, sehingga setiap layar digambar ulang manual dan angkanya bergeser.
Sisi web juga ternyata tidak sebersih dugaan awal: hanya blok `:root` yang rapi, sementara
312 deklarasi hex di luar `:root` memakai 71 nilai unik, 57 di antaranya bukan token.

Tujuan akhir: satu spesifikasi brand yang mengikat, lalu dua tempat yang menaatinya.

## 2. Hasil audit (bukti dari berkas)

Sumber Figma: `GET /v1/files/a5UcThzgsCSLuMSkZ0hxHA`, 15,5 MB, 15.460 node, 78 frame,
9 halaman. Sumber web: `versi-murni/assets/css/*.css`, `versi-lanjutan/src/index.css`,
`versi-lanjutan/tailwind.config.js`, `versi-lanjutan/src/components/Layout.jsx`.

| Metrik | Figma | Web | Selisih |
|---|---|---|---|
| Style / komponen | 0 style, 0 komponen, 0 component set | 16 variabel di `:root` | Figma tanpa sistem |
| Interaksi prototipe | 0 node | 9 layar + 8 dialog berfungsi | prototipe belum ada |
| Keluarga font | 5: Inter 5.100, Poppins 192, Plus Jakarta Sans 136, Liberation Mono 42, Cousine 35 | 2 (Poppins, Inter) | 3 keluarga asing di Figma |
| Ukuran teks | skala tidak konsisten | 18 ukuran berbeda, 56 deklarasi di luar skala | keduanya liar |
| Corner radius | 12 nilai: 8, 12, 9999, 6, 4, 20, 5, 14, 100, 16, 2, 99 | 82 deklarasi di luar {8,12,9999} | keduanya liar |
| Warna | 7 hex di luar token | 57 hex di luar token, 71 unik | web juga liar |
| Lebar frame | 1280 dan 1440 bercampur; "Tablet" juga 1280 | 1440 | klaim tablet 1024 tidak ada |
| Logo sidebar | frame 32x32, image fill, radius 0, x=24 | tile putih 36x36 r=9, gambar 88 (ink 33), inset 16 | 3 ukuran, 2 konstruksi |
| Wordmark | "Minimarket" 18/600 Plus Jakarta Sans | "Brahamart" 15/600 Poppins | beda nama dan ukuran |
| Layar | 8 layar + halaman Draft | 9 layar; React + Profil | Pengaturan tak ada di Figma |

Temuan pendukung:

- `styles: 0`, `components: 0` di akar dokumen. 8.442 frame dan 5.505 teks, semuanya manual.
- Wordmark "Minimarket" muncul dalam empat wajah: Plus Jakarta Sans 18/600 (92,4 px),
  Plus Jakarta Sans 18/700, Poppins 18/600 (101 px dan 144 px), Inter 18/600 (98 px),
  Plus Jakarta Sans 17/700 (132 px).
- Halaman Draft menduplikasi seluruh layar pada lebar 1280, jadi ada dua salinan.
- Aset logo tidak konsisten: `Brahamart_keranjang.png` adalah **JPEG 2048x2048**,
  `Brahamart_keranjang-removebg-preview.png` PNG 500x500 yang **62% kosong** (ink 189x185),
  `Brahamart Logo Transparant Background.png` 1152x768 lockup horizontal (ink 1028x277),
  `Brahamart Logo.png` 1152x768 berlatar hitam. Duplikat byte-identik ada di
  `versi-lanjutan/public/brand/`.
- Hack `width: 88px` untuk gambar 500 px di kotak 36 px ada hanya menutupi padding aset.
  Hasil hitung: ink tampil 33,3x32,6 px di tile 36 → clear space ~1,5 px per sisi.
- Simbol logo bukan line-art maupun foto: 680 warna, dominan indigo (#4040E0) + oranye (#E08000),
  luminance rata-rata 95. Di atas sidebar (#312E81, luminance ~55) simbol ini nyaris tidak
  terbaca — itu sebabnya web memakai tile putih.
- Di halaman login, versi-murni menaruh simbol yang sama langsung di panel indigo **tanpa
  tile**; ini cacat kontras yang sudah ada sekarang, bukan sekadar selisih angka.

## 3. Keputusan yang sudah diambil pengguna

1. Arah **C**: web menjadi sumber kebenaran token; Figma disesuaikan; brand guideline dibuat
   sebagai dokumen dan (setelah akses tulis terbuka) sebagai halaman di Figma.
2. Pembacaan berkas lewat REST API dengan token read-only, bukan kuota MCP.
3. MCP Figma sudah tersambung (57 tool, OAuth); menulis ke canvas menunggu plan Education.

## 4. Tujuan

- Satu spesifikasi brand berangka pasti, dipakai Figma dan kedua varian web.
- Logo punya satu konstruksi, tiga ukuran resmi, clear space terukur, dan tidak ada lagi
  penempatan yang gagal kontras.
- Figma punya style warna/teks, komponen logo, dan variabel, sehingga layar baru tidak
  digambar dengan angka acak.
- Prototipe Figma punya interaksi yang meniru perilaku web.
- Selisih Figma–web bisa diverifikasi skrip, bukan mata.

## 5. Non-tujuan

- Tidak menambah fitur produk atau alur baru.
- Tidak membuat dark mode.
- Tidak mengganti font.
- Tidak mendesain ulang tata letak; struktur halaman web dianggap benar.
- Tidak menambah layar baru ke varian mana pun (termasuk tidak membuat `profil.html`).

## 6. Anti-tujuan

Gagal bila: guideline terbit tetapi Figma tetap tanpa style dan komponen; angka di dokumen
tidak bisa ditelusuri ke node atau token; web dan Figma berbeda lagi setelah satu iterasi;
salah satu varian web tertinggal; atau normalisasi mengubah tampilan lebih dari yang
dinyatakan di §9.7 tanpa dicatat.

## 7. Batasan

- Akun Figma masih Free; menulis ke canvas ditolak sampai Education aktif (SheerID, email kampus).
- Otomasi browser di mesin ini rusak; verifikasi visual web dilakukan manual sementara.
- Dua varian web harus tetap kembar.
- Menulis ke Figma masih beta: setiap penulisan dibaca ulang untuk verifikasi.
- Proyek ini tugas kuliah yang sedang dinilai: perubahan visual harus minimal dan tercatat.

## 8. Pendekatan yang dipertimbangkan

A. **Dokumen saja.** Cepat, tetapi Figma tetap tanpa sistem dan drift terulang.

B. **Figma dulu, web menyusul.** Menuntut akses tulis lebih dulu, dan menyalin 5 font serta
   12 radius Figma ke web.

C. **Web dulu, Figma menyusul** (dipilih). Token web dirapikan dulu, guideline ditulis dari
   situ, CSS web dinormalisasi, lalu Figma dibangun ulang mengikuti spesifikasi sama.
   Tahap pertama jalan tanpa plan berbayar.

Catatan revisi: premis "web sudah bersih" ternyata hanya benar untuk `:root`. Karena itu
Tahap 1 dinaikkan lingkupnya dari "ganti logo" menjadi "tegakkan palet dan geometri", dengan
aturan normalisasi di §9.7 supaya tidak diam-diam mengubah tata letak.

## 9. Spesifikasi kanonik

### 9.1 Kanvas dan layout

- Kanvas acuan 1440 px. Sidebar 240 px, header 64 px, padding konten 24 px.
- Semua frame desktop di Figma wajib 1440 px. Frame 1280 di halaman Draft dipindah ke
  halaman `_Arsip`, tidak dihapus.
- Klaim "tablet 1024" di SRS dicabut: tidak ada permintaan tablet di brief dan tidak ada frame 1024.
- Skala spasi 4/8/12/16/24/32 untuk pekerjaan baru. Padding lama tidak diubah (§9.7).

### 9.2 Tipografi

Dua keluarga: **Poppins** (judul, 600/700) dan **Inter** (isi & angka, 400/500/600/700,
tabular numerals untuk uang). Plus Jakarta Sans, Liberation Mono, Cousine dihapus dari Figma.

| Peran | Ukuran | Berat | Keluarga |
|---|---|---|---|
| Judul halaman | 24 | 700 | Poppins |
| Judul kartu | 18 | 600 | Poppins |
| Sub-judul bagian | 16 | 600 | Poppins |
| Isi | 14 (minimum) | 400 | Inter |
| Label form | 13 | 500 | Inter |
| Meta / bantuan | 12 | 500 | Inter |
| Total kasir | 36 | 700 | Inter |
| Kembalian | 32 | 700 | Inter |
| Wordmark sidebar | 18 | 600 | Poppins |

### 9.3 Warna

Palet kanonik = **ramp 35 nilai** + alias semantik. Setiap hex di Figma maupun web harus
berasal dari ramp ini. Nilai diambil dari yang sudah dipakai, bukan dikarang.

| Hue | Langkah dan nilai |
|---|---|
| slate | 50 #F8FAFC · 100 #F1F5F9 · 200 #E2E8F0 · 300 #CBD5E1 · 400 #94A3B8 · 500 #64748B · 600 #475569 · 700 #334155 · 800 #1E293B |
| indigo | 50 #EEF2FF · 100 #E0E7FF · 200 #C7D2FE · 300 #A5B4FC · 500 #4F46E5 · 600 #4338CA · 700 #3730A3 · 800 #312E81 |
| green | 50 #F0FDF4 · 100 #DCFCE7 · 500 #22C55E · 700 #15803D · 800 #166534 |
| amber | 50 #FFFBEB · 100 #FEF3C7 · 500 #F59E0B · 800 #A34100 |
| red | 50 #FEF2F2 · 100 #FEE2E2 · 500 #EF4444 · 700 #B91C1C · 800 #C81E1E |
| blue | 50 #EFF6FF · 100 #DBEAFE · 500 #3B82F6 · 700 #1E40AF |

Alias semantik (nama yang dipakai CSS dan Figma, menunjuk ke ramp):

- permukaan: `surface` = white, `surface-page` = slate-50, `surface-muted` = slate-100
- garis: `border` = slate-200
- teks: `text-primary` = slate-800, `text-secondary` = slate-500, `text-on-dark` = indigo-200
- aksi: `primary` = indigo-500, `primary-hover` = indigo-600, `sidebar` = indigo-800
- status: `success` = green-500, `success-text` = green-700, `success-bg` = green-50,
  `warning` = amber-500, `warning-text` = amber-800, `warning-bg` = amber-50,
  `danger` = red-500, `danger-text` = red-700, `danger-bg` = red-50,
  `info` = blue-500, `info-text` = blue-700, `info-bg` = blue-50

Pemetaan hex liar yang dihapus:

| Hex lama | Diganti |
|---|---|
| #3525CD, #3E3A9E | indigo-700 #3730A3 |
| #C3C0FF, #D7D8F4, #A5B4FC | indigo-200 |
| #F0F3FF | indigo-50 |
| #111C2D | slate-800 |
| #EEF2F7 | slate-100 |
| #EFFBF3 | green-50 |
| #475569 | slate-600 |

Catatan kontras: `#15803D` dipakai 27 kali sebagai teks sukses. Ia dipertahankan sebagai
`success-text`; jangan dipaksa ke `success` #22C55E karena kontras teks gagal.

### 9.4 Bentuk dan elevasi

- Radius resmi: 8 (input, tombol, badge kecil), 12 (kartu, dialog), 9999 (pill).
- Pemetaan lengkap nilai liar: 2/4/5/6/7/9/10/11/13 → 8; 14/16/20 → 12; 99/100 → 9999.
- Bayangan hanya satu: `0 1px 3px rgba(15,23,42,0.08)`; dialog memakai bayangan lebih tebal
  + backdrop.

### 9.5 Logo

Aset kanonik (raster, bukan vektor — simbol punya gradasi 680 warna, trace akan merusaknya):

- `brand/logo-symbol@1x.png` 32 px, `@2x` 64 px, `@3x` 96 px — sumber
  `Brahamart_keranjang-removebg-preview.png` dipotong ke bbox ink (189x185 → 1:1 dengan
  padding 0,2% agar tidak menyempit) lalu diekspor ulang.
- `brand/logo-lockup.png` untuk latar terang, dari lockup 1152x768 (ink 1028x277), dipotong
  ke bbox alfa. Tidak ada lockup putih: wordmark putih di panel indigo adalah teks CSS,
  bukan berkas gambar, supaya tidak ada aset kedua yang bisa menyimpang.
- Dilarang dipakai di UI: `Brahamart_keranjang.png` (JPEG) dan `Brahamart Logo.png` (latar hitam).

Konstruksi dan ukuran:

| Konteks | Ink simbol | Tile | Radius tile | Wordmark |
|---|---|---|---|---|
| Sidebar 240 px | 24x24 | 36x36 putih | 8 | 18/600 Poppins, gap 10 |
| Login, di panel indigo | 32x32 | 48x48 putih | 12 | 24/700 putih, sub 14 indigo-200 |
| Lockup dokumen | 32x32 | tanpa tile di latar terang | — | 24/700 slate-800 |

Aturan ruang:

- Padding dalam tile: 6 px per sisi (ink 24 dalam tile 36), yaitu 0,25x ink.
- Ruang lindung di luar tile: 12 px (0,5x ink) ke elemen lain.
- Gap 10 px antara tile dan wordmark adalah bagian dari lockup, bukan ruang lindung.
- Tinggi baris sidebar 64 px, tile di-center vertikal, inset kiri 16 px.

Larangan: simbol berwarna langsung di atas indigo (gagal kontras), JPEG, bayangan, rotasi,
regangan tak proporsional, recolor, crop manual, simbol di atas foto.

Nama brand: **Brahamart** sebagai wordmark; "Sistem POS Minimarket" sebagai sub-label.
Figma saat ini menulis "Minimarket" dan harus diganti.

### 9.6 Komponen wajib di Figma

Tombol (primary/secondary/danger/pill), input + label + pesan error, tabel (header, baris,
sel angka rata kanan), badge status (5 varian), kartu statistik, dialog (judul/isi/footer),
toast (sukses/gagal), empty state, item sidebar (aktif/non-aktif), logo (3 varian).

### 9.7 Aturan normalisasi (berlaku surut, dibatasi)

Normalisasi hanya menyentuh nilai yang tidak menggeser tata letak:

- **Radius**: seluruh 82 deklarasi dinormalisasi ke {8,12,9999}. Radius tidak memengaruhi
  aliran layout, jadi aman.
- **Warna**: seluruh 312 deklarasi hex dipetakan ke ramp §9.3. Tidak ada perubahan
  ukuran, hanya nilai warna; tiap perubahan dicatat di tabel pemetaan.
- **Ukuran font**: hanya diperbaiki bila selisih ke langkah skala ≤ 1 px (23→24, 19→18,
  17→18, 15→14/16). Selisih > 1 px dicatat sebagai temuan, tidak diubah. Ukuran display
  56 dan 78 (emoji produk) dikecualikan.
- **Spasi/padding**: tidak diubah sama sekali di iterasi ini.
- Setiap penyimpangan yang dibiarkan dicatat di `docs/brand-guidelines.md` bagian
  "Selisih yang disengaja".

## 10. Tahap 1 — web (bisa dikerjakan sekarang)

1. Buat aset kanonik di `brand/` (kedua varian) dan hapus ketergantungan pada hack 88 px.
2. Satukan markup logo jadi satu struktur: tile 36 → simbol 24 → wordmark 18/600.
   Sembilan halaman versi-murni, satu `Layout.jsx` di versi-lanjutan.
3. Perbaiki cacat kontras login: tile 48 putih + simbol 32, wordmark putih 24.
4. Tegakkan palet: tambahkan ramp 35 nilai + alias ke `:root` (versi-murni) dan
   `tailwind.config.js` (versi-lanjutan). Varian React memakai kelas Tailwind, jadi warna
   palet dipetakan lewat `theme.extend`, bukan hex langsung.
5. Normalisasi radius dan warna menyusul §9.7, per berkas, dengan tabel pemetaan.
6. Tulis `docs/brand-guidelines.md` + ekspor PDF untuk lampiran tugas.
7. Skrip `tools/brand-audit.py` dengan dua mode:
   - mode CSS: hex di luar ramp, radius di luar {8,12,9999}, font-family di luar token,
     ukuran teks < 14 px untuk isi;
   - mode JSX: kelas warna Tailwind di luar palet yang diizinkan, `rounded-*` di luar
     {rounded-lg=8, rounded-xl=12, rounded-full=9999}, ukuran teks `text-[..px]` di luar skala.

## 11. Tahap 2 — Figma (setelah Education aktif)

1. Halaman `_Brand Guidelines`: grid logo, clear space, ukuran, palet, type scale, radius,
   do/don't, dengan instance komponen asli.
2. Paint style untuk 35 nilai ramp + 14 alias, text style 9, effect style 1.
3. Komponen logo (simbol, simbol-on-tile, lockup) + komponen UI §9.6; ganti seluruh layer
   logo lama dengan instance.
4. Normalisasi: font asing → Poppins/Inter; radius → {8,12,9999}; frame → 1440; warna → ramp.
5. Pindahkan halaman Draft ke `_Arsip`.
6. Buat halaman `Pengaturan` agar jumlah layar sama dengan web (9). Profil tidak dibuat
   karena hanya ada di varian React dan menambah layar dilarang (§5).
7. Pasang interaksi prototipe (§12).
8. Verifikasi ulang dengan skrip audit dan baca balik setiap hasil tulis.

## 12. Paritas layar dan interaksi

Peta layar bersama: Login, Dashboard, Kasir, Produk, Stok, Riwayat, Laporan, Pengguna,
Pengaturan (9). Figma belum punya Pengaturan; Profil di luar lingkup.

Interaksi minimum, diturunkan dari perilaku web:

- Sidebar: klik item → pindah frame (9 tujuan, peran admin).
- Kasir: klik produk → keranjang; bayar → dialog pembayaran; konfirmasi → struk; tutup → Kasir.
- Produk: tambah/ubah/hapus dialog, konfirmasi hapus, toast sukses/gagal.
- Stok: dialog penyesuaian, konfirmasi, toast.
- Riwayat: detail, dialog void + validasi alasan, pratinjau struk.
- Laporan: dialog rentang tanggal, ekspor, state kosong.
- Pengguna: tambah/ubah/reset/nonaktif, validasi form.
- Login: masuk → Dashboard; validasi gagal → pesan error.

Transisi: dialog Smart Animate 200 ms ease-out; perpindahan sidebar Instant (web multi-halaman).

## 13. Verifikasi

Figma (skrip membaca REST JSON):

- `styles > 0`, `components > 0`, `componentSets > 0`.
- `fontFamily` semua teks ∈ {Poppins, Inter}.
- `cornerRadius` ∈ {8, 12, 9999}.
- Semua fills SOLID ∈ ramp §9.3.
- Semua top-level frame = 1440 lebar.
- `interactions > 0` untuk setiap layar; setiap tujuan valid.

Web:

- Mode CSS: 0 hex di luar ramp, 0 radius di luar set, 0 font-family di luar token.
- Mode JSX: 0 kelas warna di luar palet izin, 0 `rounded-*` di luar peta.
- Logo: satu struktur markup di semua halaman; tidak ada `width: 88px`.
- Kedua varian identik secara visual (screenshot manual selama otomasi browser rusak).

## 14. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Education ditolak/tertunda | Tahap 2 tertahan | Tahap 1 tetap bernilai; dokumen + web selesai dulu |
| Menulis ke Figma masih beta | Hasil perlu dibersihkan | Baca balik tiap penulisan, verifikasi per halaman |
| Kuota MCP 20/bulan bila Education gagal | Pekerjaan Figma lambat | Baca lewat REST; tulis dikelompokkan per batch |
| Normalisasi menggeser tampilan | Nilai tugas berisiko | Batasi ke §9.7, catat tiap perubahan |
| Otomasi browser rusak | Verifikasi visual manual | Perbaiki lewat `hermes tools`; sementara pakai ekspor PNG |
| Dua varian menyimpang | Dinilai tidak konsisten | Kerjakan berpasangan, audit di keduanya |

## 15. Yang diserahkan ke builder

Urutan refactor CSS, penamaan kelas, apakah token dipasang sebagai custom properties di kedua
varian atau diubah ke utilities penuh, isi visual halaman Brand Guidelines, format PDF.

## 16. Pertanyaan terbuka

Satu: apakah normalisasi §9.7 (radius seluruhnya, warna seluruhnya, ukuran font dengan
selisih ≤1 px) dijalankan pada semua layar, atau dibatasi pada logo dan palet saja?
