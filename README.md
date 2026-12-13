# Brahamart — Sistem Kasir Minimarket Sederhana

Proyek mata kuliah Web Based Programming (Sistem Informasi, SATU University). Repositori ini memuat **dua implementasi** dari kebutuhan yang sama, dokumen SRS, dan hasil audit kode.

| Folder | Isi |
| --- | --- |
| `versi-murni/` | HTML, CSS, dan JavaScript murni tanpa build tool. Data di `localStorage`. |
| `versi-lanjutan/` | React 18 + Vite + Tailwind CSS (komponen bergaya shadcn/ui), React Router, Zustand, TanStack Query, React Hook Form + Zod, Lucide Icons. |
| `docs/` | SRS (versi 1.7, termasuk ekspor PDF), design system, laporan audit, dan mockup Figma. |
| `supabase/` | Lapisan basis data untuk versi-lanjutan: skema, RLS, RPC, seed, dan uji lokal (lihat `supabase/README.md`). |

## Demo

- Versi React (versi-lanjutan): <https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/>
- Versi HTML murni (versi-murni): <https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/murni/>

Kedua alamat itu dibangun dan dipasang otomatis oleh GitHub Actions setiap kali ada push ke
`main` (`.github/workflows/pages.yml`). Tidak ada langkah deploy manual.

## Menjalankan

### versi-murni (tanpa instalasi)

```bash
cd versi-murni
python -m http.server 8000     # atau ekstensi Live Server di VS Code
# buka http://localhost:8000/login.html
```

Halaman harus dibuka lewat server (`http://`), bukan `file://`, karena login memakai `crypto.subtle` yang diblokir sebagian peramban pada protokol file.

### versi-lanjutan (React)

```bash
cd versi-lanjutan
npm install
npm run dev       # http://localhost:5173
npm run build     # hasil statis di dist/
```

### versi-lanjutan dengan backend Supabase (opsional)

Jalur bawaan tetap `localStorage` (`VITE_DATA_BACKEND=local`) agar demo tidak butuh server. Untuk memakai PostgreSQL + Auth + RLS:

```bash
# 1. jalankan supabase/schema.sql → functions.sql → policies.sql → seed.sql
#    di Supabase Dashboard → SQL Editor (urutan tidak boleh dibalik)
# 2. salin kredensial lalu nyalakan backend
cd versi-lanjutan
cp .env.example .env.local     # isi VITE_SUPABASE_URL dan VITE_SUPABASE_ANON_KEY
# ubah VITE_DATA_BACKEND=supabase di .env.local
npm run dev
```

Akun contoh jalur Supabase: `admin@brahamart.test`/`admin123` dan `kasir@brahamart.test`/`kasir123` (form login juga menerima username `admin`/`kasir`). Rincian, aturan RLS, dan cara menguji tanpa kredensial: `supabase/README.md`.

## Akun contoh

Dibuat otomatis saat halaman login pertama kali dibuka.

| Peran | Username | Password | Kode staf |
| --- | --- | --- | --- |
| Admin | `admin` | `admin123` | `ADM-0101` |
| Kasir | `kasir` | `kasir123` | `KSR-0881` |

Kredensial ini hanya untuk demo dan tidak ditampilkan pada halaman login. Ganti sebelum dipakai nyata.

## Fitur yang tersedia di kedua varian

- Login/logout dengan dua peran, kunci 5 percobaan gagal, sesi berakhir setelah 30 menit idle.
- Kasir: pencarian/scan barcode, keranjang, qty, diskon item & transaksi (di atas 10% perlu persetujuan Admin), pembayaran tunai/QRIS/debit, kembalian, struk cetak, pengurangan stok otomatis.
- Produk: CRUD barang dan kategori, pencarian, filter kategori/status stok, nonaktifkan (soft delete), pagination 10 baris.
- Stok: daftar ketersediaan, penyesuaian dengan alasan wajib, kartu stok.
- Riwayat: daftar transaksi (pagination), detail, cetak ulang, void oleh Admin dengan pengembalian stok.
- Laporan: filter periode/kasir/kategori, ringkasan, produk terjual, grafik tren, ekspor CSV (Blob) dan PDF (jsPDF).
- Pengguna: tambah/ubah/nonaktifkan akun, reset password, perlindungan Admin terakhir, kode staf otomatis.
- Profil Saya: ubah nama/kontak/foto dan ganti password sendiri.
- Pengaturan: identitas toko, PPN, pembulatan, metode pembayaran, cadangan JSON/CSV.
- Shortcut kasir: `F1` cari, `F4` diskon, `F9` batal, `Enter` proses bayar.

## Brand

- `docs/brand-guidelines.md` dan `docs/Brand Guidelines - Brahamart.pdf` — spesifikasi resmi logo,
  warna, tipografi, dan bentuk. Angkanya berasal dari `brand/tokens.json`; jangan sunting dokumen
  manual, jalankan `python3 tools/gen_brand_doc.py`.
- Logo kanonik ada di `brand/` (simbol 1x/2x/3x dan lockup), disalin ke folder aset kedua varian.
- `python3 tools/brand_audit.py --mode css --root versi-murni` dan `--mode jsx --root versi-lanjutan`
  memeriksa penyimpangan; keduanya harus melaporkan 0 temuan sebelum rilis.

## Dokumen

- `docs/diagrams/` — seluruh diagram UML SRS sebagai SVG (use case, class, ERD, 4 activity, 1 sequence),
  dihasilkan `python3 tools/gen_diagrams.py`.
- PDF SRS dibangun dengan `python3 tools/gen_srs_pdf.py` dari markdown yang sama, jadi dokumen dan
  diagram tidak bisa menyimpang.

- `docs/SRS Website Sistem Kasir Minimarket Sederhana.md` — SRS v1.9 (struktur urut system analyst: fungsi sistem dan UML di depan, antarmuka/brand/style guide di akhir). Bab 2–6 adalah rencana/acuan kebutuhan; Bab 8 memuat catatan implementasi: perbedaan rencana vs kode, pemetaan nama field Indonesia ↔ Inggris, batasan keamanan, keterangan dua varian, dan status teknologi terhadap Bab 2.7.
- `docs/SRS Website Sistem Kasir Minimarket Sederhana v1.9.pdf` — hasil ekspor SRS 1.8 (29 halaman: cover, daftar isi, Bab 1–8) untuk pengumpulan dan evaluasi.
- `docs/AUDIT.md` — audit kode: kekuatan, temuan yang diperbaiki, temuan terbuka, matriks pengujian, dan matriks bukti uji regresi 18 November 2026 (§5).
- `tools/uji/` — perkakas uji regresi (driver CDP + generator langkah uji) untuk mereproduksi matriks bukti di `docs/AUDIT.md` §5.
- `docs/CONFORMANCE.md` — matriks kesesuaian FR-01…FR-19 dan NFR-01…NFR-10 per varian, plus daftar butir tampilan yang belum konsisten dan rencana penutupannya.
- `docs/design.md` — design system (warna, tipografi, komponen).
- `docs/mockup/` — gambar mockup per layar.

## Catatan desain

Seluruh teks isi minimal 14 px sesuai `docs/design.md` §3 dan NFR-01. Warna mengikuti token: indigo `#4F46E5`, sidebar `#312E81`, amber `#F59E0B`, hijau `#22C55E`, merah `#EF4444`, biru `#3B82F6`.

## Batasan yang diketahui

Data disimpan di `localStorage` peramban: tidak tersinkron antar perangkat dan hilang bila data situs dibersihkan. Password di-hash SHA-256 tanpa salt, dan pembatasan peran hanya ditegakkan di sisi klien. Rincian dan rencana perbaikan ada di SRS Bab 8.3.

## Deployment

- **Live (versi-lanjutan):** <https://minimarket.axtra.tech/#/login> — dihosting sementara di VPS pribadi (bantuan rekan), dibangun dari `versi-lanjutan/dist/`.
- `versi-murni/` — unggah folder apa adanya ke Netlify/Vercel/GitHub Pages sebagai situs statis.
- `versi-lanjutan/` — `npm run build`, lalu unggah `dist/`. Routing memakai `HashRouter` sehingga tidak memerlukan aturan rewrite.
- **Desain (Figma):** <https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=51-1828&t=rGvct3xhOmWcE3gQ-1>

## Akun demo di situs live

`admin` / `admin123` (ADM-0101) · `kasir` / `kasir123` (KSR-0881). Data tersimpan di `localStorage` peramban masing-masing pengunjung, jadi setiap orang mulai dari data seed.
