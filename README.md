# Brahamart · Sistem Kasir Minimarket Sederhana

Jonathan Farrell Abraham · 2910013263 · Web Based Programming · Sistem Informasi · SATU University

Brahamart membantu kasir mencatat penjualan dan mencetak struk. Admin dapat memeriksa mutasi stok, membatalkan transaksi, mengelola pengguna, dan mengekspor laporan.

## Akses penilaian

| Bahan | Tautan | Yang dapat diperiksa |
| --- | --- | --- |
| 01 · Website | [Buka aplikasi](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/) | Demo React di GitHub Pages |
| 02 · Figma | [Buka daftar isi desain](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=100-2) | Layar utama, dialog, validasi, dan alur prototipe |
| 03 · SRS | [Baca PDF](docs/SRS.pdf) · [Unduh PDF](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/raw/refs/heads/main/docs/SRS.pdf) | Kebutuhan, use case, [diagram](docs/diagrams/) dan skenario pengujian |
| 04 · GitHub | [Repositori](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana) · [Kode sumber React](versi-lanjutan/src/) | Implementasi yang digunakan oleh demo dan SRS |

## Mencoba aplikasi

| Peran | Username | Password | Kode staf |
| --- | --- | --- | --- |
| Admin | `admin` | `admin123` | `ADM-0101` |
| Kasir | `kasir` | `kasir123` | `KSR-0881` |

1. Masuk sebagai **Kasir**, pilih produk, lalu selesaikan pembayaran tunai.
2. Buka **Riwayat** dan cocokkan total transaksi dengan struk.
3. Keluar dan masuk sebagai **Admin**. Periksa perubahan stok dan laporan hari ini.

Gunakan profil peramban yang sama untuk kedua akun. Demo menyimpan data di `localStorage` masing-masing pengunjung. Gunakan data contoh saja.

## Isi repositori

- [Aplikasi React](versi-lanjutan/) dan [titik masuk aplikasi](versi-lanjutan/src/main.jsx)
- [Dokumentasi dan hasil pengujian](docs/) serta [skrip uji](tools/uji/)
- [Implementasi HTML, CSS, dan JavaScript murni](versi-murni/) · [Demo pembanding](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/murni/)
- [Backend Supabase opsional](supabase/) dan [konfigurasi deployment](.github/workflows/pages.yml)

## Menjalankan aplikasi React secara lokal

```bash
cd versi-lanjutan
npm ci
npm run dev
```

Buka alamat yang muncul di terminal. Gunakan `npm run build` untuk membuat hasil produksi di `dist/`. GitHub Actions menerbitkan kedua demo saat ada push ke `main`.

<details>
<summary>Menjalankan implementasi pembanding dan Supabase</summary>

### versi-murni (tanpa instalasi)

```bash
cd versi-murni
python -m http.server 8000     # atau ekstensi Live Server di VS Code
# buka http://localhost:8000/login.html
```

Halaman harus dibuka lewat server (`http://`), bukan `file://`, karena login memakai `crypto.subtle` yang diblokir sebagian peramban pada protokol file.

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

</details>
