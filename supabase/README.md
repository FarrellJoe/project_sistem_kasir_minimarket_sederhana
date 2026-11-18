# Backend Supabase — Brahamart POS (versi-lanjutan)

Lapisan basis data untuk **versi-lanjutan** saja. `versi-murni/` tetap sepenuhnya
`localStorage` dan tidak memakai folder ini; kontrak kunci penyimpanan bersama
hanya berlaku pada jalur lokal.

Isi folder mengikuti struktur yang dijanjikan SRS Bab 7.8:

| Berkas | Isi |
| --- | --- |
| `schema.sql` | 10 tabel, indeks, constraint, trigger `updated_at`, generator nomor transaksi |
| `functions.sql` | Fungsi bantu + RPC atomik: `checkout`, `void_transaction`, `adjust_stock`, `update_profile`, `verify_admin_approval`, pembatasan login |
| `policies.sql` | Row Level Security per peran, plus trigger yang mengunci kolom sensitif `profiles` |
| `seed.sql` | 2 akun Auth, 2 profil, 6 kategori, 30 produk, 1 baris pengaturan |
| `tests/local-bootstrap.sql` | Tiruan role/skema `auth` Supabase + stub pgcrypto (hanya untuk uji lokal) |
| `tests/db-test.mjs` | 71 pemeriksaan skema, RLS, dan RPC di Postgres WASM |

## Urutan eksekusi

```
schema.sql → functions.sql → policies.sql → seed.sql
```

`policies.sql` memakai `public.is_admin()` dari `functions.sql`, jadi urutan ini
tidak boleh dibalik.

## Memasang ke proyek Supabase

1. Buat proyek di <https://supabase.com/dashboard> (region terdekat, mis. Singapore).
2. Buka **SQL Editor**, tempel isi keempat berkas sesuai urutan di atas, jalankan satu per satu.
   Alternatif CLI:

   ```bash
   supabase link --project-ref <ref>
   psql "$SUPABASE_DB_URL" -f supabase/schema.sql
   psql "$SUPABASE_DB_URL" -f supabase/functions.sql
   psql "$SUPABASE_DB_URL" -f supabase/policies.sql
   psql "$SUPABASE_DB_URL" -f supabase/seed.sql
   ```

3. Salin **Project URL** dan **anon key** ke `.env.local` di `versi-lanjutan/`
   (lihat `.env.example`). Kunci `service_role` **tidak** dipakai aplikasi.
4. Nyalakan backend di aplikasi: `VITE_DATA_BACKEND=supabase`, lalu `npm run dev`.

## Akun contoh

| Peran | Email | Username | Password | Kode staf |
| --- | --- | --- | --- | --- |
| Admin | `admin@brahamart.test` | `admin` | `admin123` | ADM-0101 |
| Kasir | `kasir@brahamart.test` | `kasir` | `kasir123` | KSR-0881 |

Form login menerima username maupun email: `public.login_email_for()` menerjemahkan
username ke email karena Supabase Auth melakukan sign-in dengan email.

Ganti password akun contoh sebelum dipakai nyata.

## Keamanan yang sekarang ditegakkan di server

| Aturan | Di mana |
| --- | --- |
| Kasir hanya membaca produk aktif, transaksi miliknya, dan kartu stoknya | `policies.sql` |
| Kasir tidak bisa menulis produk/pengaturan/pengguna | RLS + tidak ada policy tulis |
| Total, kembalian, diskon, PPN dihitung ulang dari harga di basis data | `checkout()` |
| Diskon > 10% butuh persetujuan Admin yang diverifikasi dengan bcrypt | `verify_admin_approval()` + token sekali pakai di `checkout()` |
| Void hanya Admin, alasan wajib, stok dikembalikan | `void_transaction()` |
| Penyesuaian stok hanya Admin, alasan wajib, compare-and-set `expectedStock` | `adjust_stock()` |
| 5 percobaan login gagal = kunci 5 menit | `login_attempts` + `register_login_failure()` |
| Pesanan dan stok berubah dalam satu transaksi database | `checkout()` (satu fungsi, satu transaksi) |

Nomor transaksi dibuat `next_transaction_id()` dari tabel penghitung harian,
sehingga dua kasir yang menyimpan bersamaan tetap mendapat nomor berbeda
(format `TRX-YYYYMMDD-NNNN`, zona waktu `Asia/Jakarta`).

## Menguji tanpa kredensial proyek

```bash
npm i --no-save @electric-sql/pglite
node supabase/tests/db-test.mjs
```

Hasil terakhir: **71 lulus, 0 gagal** (18 November 2026) — mencakup seed,
visibilitas RLS per peran, checkout Rp 15.500 / kembalian Rp 4.500, penolakan
stok kurang, harga berubah, uang kurang, diskon 20% tanpa/tanpa-ulang token
persetujuan, void + pengembalian stok, penyesuaian stok + `expectedStock` basi,
proteksi kolom profil, dan urutan nomor transaksi.

Catatan: PGlite tidak menyertakan `pgcrypto`, jadi uji lokal memakai tiruan
`crypt`/`gen_salt` (`localstub$…`). Yang diuji adalah **alur** pemeriksaan
password, bukan algoritme bcrypt-nya.

## Hal yang belum bisa dilakukan sepenuhnya dari browser

Pembuatan akun Auth dan reset password pengguna lain memerlukan **service_role
key**, yang tidak boleh ada di aplikasi web. Dua operasi FR-09 itu perlu
Edge Function (`admin-create-user`, `admin-reset-password`) yang memegang kunci
tersebut di sisi server. Sampai fungsi itu ada, halaman Pengguna di jalur
Supabase hanya bisa mengubah profil, menonaktifkan akun, dan mengubah peran —
menambah akun dan reset password memunculkan pesan yang menjelaskan hal ini.
