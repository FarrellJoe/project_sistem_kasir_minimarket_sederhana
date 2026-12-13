# Catatan Lanjutan (Handoff)

Terakhir diperbarui: 13 Desember 2026 (brand guidelines + normalisasi desain)
Repo: https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana (branch `main`)
Lokal: `D:\brahamart-kasir\brahamart-kasir`

Dokumen ini untuk melanjutkan pekerjaan di sesi berikutnya tanpa membaca ulang seluruh percakapan.


## Status 13 Desember 2026 — brand guidelines dan paritas desain

| Area | Status |
| --- | --- |
| `brand/tokens.json` sebagai satu sumber warna/radius/tipe | Selesai |
| Aset logo kanonik (`brand/logo-symbol@1x..3x`, `logo-lockup.png`) | Selesai, dipakai kedua varian |
| Satu komponen logo (`.app-brand` / `BrandMark`) menggantikan 4 keluarga kelas lama | Selesai |
| Radius dinormalisasi (106 deklarasi) | Selesai, 0 temuan |
| 94 deklarasi hex liar dipetakan ke palet (38 nilai unik) | Selesai, 0 temuan |
| Ukuran tipe selisih ≤1 px dinormalisasi (32 deklarasi) | Selesai |
| `docs/brand-guidelines.md` + PDF | Selesai |
| Skrip audit CSS/JSX + 53 test | Selesai, semua lulus |
| Tahap Figma (token, komponen, halaman Brand Guidelines, prototipe) | Tertunda: menunggu plan Figma Education aktif |

Catatan Figma: berkas `a5UcThzgsCSLuMSkZ0hxHA` punya 0 style, 0 komponen, dan 0 interaksi.
MCP Figma sudah tersambung lewat OAuth (57 tool) tetapi menulis ke canvas butuh plan
Professional/Education dengan Full seat. Rancangan dan rencana kerjanya ada di
`docs/superpowers/specs/` dan `docs/superpowers/plans/`.


## SRS v1.9 (13 Desember 2026)

Struktur SRS diurutkan ulang: Bab 2 fungsi sistem, Bab 3 UML, Bab 4 model data, Bab 5 non-fungsional,
Bab 6 arsitektur, Bab 7 catatan implementasi, Bab 8 lampiran, Bab 9 antarmuka, Bab 10 brand guidelines,
Bab 11 style guide. Tiga placeholder diagram dihapus; seluruh diagram kini SVG nyata di `docs/diagrams/`
(`python3 tools/gen_diagrams.py`). PDF 32 halaman dibangun `python3 tools/gen_srs_pdf.py`; versi v1.6-v1.8
dibiarkan sebagai riwayat.

## 1. Status hari ini

| Area | Status |
| --- | --- |
| Audit kode + 9 temuan diperbaiki (versi-murni) | Selesai, teruji |
| SRS diperbarui ke 1.4 (Bab 8 catatan implementasi, 8.6 dua varian) | Selesai |
| versi-lanjutan dibangun ulang dengan React 18 + Vite + Tailwind + shadcn-style | Selesai, `npm run build` sukses |
| Tipografi dinaikkan ke ≥14 px di kedua varian | Selesai, terukur 0 elemen di bawah ambang |
| Tahap 1 konsistensi tampilan (React) | Selesai, teruji |
| Tahap 2 celah fungsional: FR-14, FR-19, NFR-02, NFR-03 | **Selesai, teruji di browser** |
| Tahap 3 (uji regresi formal 19 FR; SRS sudah di 1.6) | **Selesai 18 Nov**: 22 skenario lulus di kedua varian, matriks bukti di `docs/AUDIT.md` §5 |
| Audit ulang SRS 16 Nov: 5 selisih diperbaiki (filter kategori, laba, grafik tren, peringatan harga, guard nonaktifkan diri) | Selesai, teruji |
| Mark logo Brahamart diperbesar (88 px di tile 36 px, 128 px di tile 48 px) | Selesai |
| Tech stack Bab 2.7: Recharts 3 (grafik) + jsPDF 4 (PDF laporan), halaman berat di-lazy | Selesai, teruji |
| SRS naik ke 1.5 (Bab 8.7 status teknologi) + README/CONFORMANCE diperbarui | Selesai |
| SRS 1.6: Bab 2–6 dinyatakan sebagai rencana (1.2, 1.4, 2.1, 2.4, 6.3) dengan rujukan ke Bab 8, ekspor PDF 29 halaman | Selesai, terverifikasi |
| Uji regresi 22 skenario × 2 varian (Tahap 3), matriks di `docs/AUDIT.md` §5 | Selesai 18 Nov, 0 error JS |
| Backend Supabase untuk versi-lanjutan: skema, RLS, RPC, seed, adaptor + saklar `VITE_DATA_BACKEND` | Selesai & teruji lokal (71 pemeriksaan); proyek Supabase belum dibuat |
| Edge Function `admin-create-user` dan `admin-reset-password` (service_role di sisi server) | Ditulis + tersambung ke halaman Pengguna; belum di-deploy (butuh proyek) |
| SRS 1.7: Bab 6.3 & 8.7 diperbarui, PDF 29 halaman diekspor ulang | Selesai, terverifikasi |
| Tautan Figma + URL deploy dicantumkan (SRS 1.8, PDF 29 halaman) | Selesai: <https://minimarket.axtra.tech/#/login> |

## 2. Yang selesai di Tahap 2

| Butir | Berkas | Bukti uji (16 Nov) |
| --- | --- | --- |
| FR-14 diskon per item + persetujuan Admin >10% | `stores/index.js` (`itemDiscounts`, `computeCartTotals`), `lib/api.js` (`verifyAdminApproval`), `pages/Kasir.jsx`, `pages/Riwayat.jsx` | Kasir memakai diskon 20% pada Rp 500 → diminta username/password Admin; setelah `admin`/`admin123` total jadi Rp 400, item tersimpan `discount: 100`, `discountType: percent`, `discountValue: 20`, `discountApprovedBy: "Rina Pratama"`, log `sale.discount.approve`. Admin sendiri tidak diminta persetujuan; diskon 5% tidak memicu blok Admin |
| FR-19 Profil Saya | `pages/Profil.jsx` (baru), `lib/api.js` (`getMyProfile`, `updateProfile`, `changePassword`), `App.jsx` route `/profil`, `components/Layout.jsx` menu + hint | Nama berubah → topbar & `kasir_session` ikut berubah; kontak tidak valid ditolak; password lama salah ditolak; password baru bisa dipakai login (lalu dikembalikan ke `admin123`) |
| NFR-02 pagination 10 baris | `components/ui.jsx` (`Pagination`), `Produk.jsx`, `Riwayat.jsx`, `Pengguna.jsx` | 24 produk → "Menampilkan 1–10 dari 24 produk", halaman 2 = baris 11–20; pencarian mengembalikan ke halaman 1 |
| NFR-03 timer idle 30 menit | `App.jsx` (efek aktivitas + interval 15 dtk), `lib/api.js` (`touchSession`, `getSession` tidak lagi memperpanjang saat dibaca) | `lastActivityAt` dimundurkan 31 menit → halaman dialihkan ke `#/login`, `kasir_session` terhapus |

Error JS selama uji akhir: 0. Ukuran font minimum terukur di `/profil` dan `/kasir`: 14 px.

## 3. Yang selesai di Tahap 1

1. Kotak hint sidebar per halaman (`HINTS` di `components/Layout.jsx`) — teks disamakan dengan versi-murni.
2. Topbar lengkap: tanggal, nama pengguna, kode staf, avatar inisial, lencana peran.
3. Header terminal kasir: "Terminal Kasir 01", shift otomatis dari jam, `Kasir ID` (staffCode), status "Lokal · siap transaksi", jumlah struk hari ini, sesi tidak aktif 30 menit.
4. Panel produk cepat (4 produk, prioritas id `plastic/tea/bread/lighter`) yang menambah langsung ke keranjang.
5. Struk: barcode dekoratif (`.receipt-barcode` di `index.css`), baris PPN, dan tombol ukuran 58/80 mm di dialog (menimpa nilai Pengaturan untuk sesi itu).

Bukti uji: header menampilkan `Shift Malam · Kasir ID: ADM-0101 ... Struk hari ini: 2`, klik produk cepat → keranjang 1 baris total Rp 500, struk `size=80`, barcode 34 px, tombol 58 mm mengubah `data-size`, nol error JS.

## 4. Yang belum

1. ~~Uji regresi formal 19 FR di kedua varian, isi matriks bukti di `docs/AUDIT.md`.~~ Selesai 18 Nov: 22 skenario, versi-murni 25/25 asersi, versi-lanjutan 24/24 asersi, 0 error JS. Matriks di `docs/AUDIT.md` §5.
2. ~~SRS naik ke 1.5: catat Tahap 2 di Bab 8~~ Selesai 17 Nov (naik ke 1.6 sekalian: redaksi rencana vs realisasi pada 1.2/1.4/2.1/2.4/6.3, PDF 29 halaman di `docs/SRS Website Sistem Kasir Minimarket Sederhana v1.6.pdf`).
3. Administratif: tautan berkas Figma (masukkan ke README + `docs/design.md`) dan URL deploy statis.
4. Opsional: foto profil di topbar; samakan ukuran pagination versi-murni (7–8) dengan versi-lanjutan (10); samakan umpan balik qty melebihi stok (toast di murni vs klem tanpa pesan di React).

## 5. Cara menjalankan dan menguji

```bash
# versi-murni
cd versi-murni && python -m http.server 8000     # http://localhost:8000/login.html

# versi-lanjutan (dev)
cd versi-lanjutan && npm install && npm run dev   # http://localhost:5173

# versi-lanjutan (uji hasil build)
cd versi-lanjutan && npm run build
cd dist && python -m http.server 8125             # http://localhost:8125/
```

Akun: `admin` / `admin123` (ADM-0101), `kasir` / `kasir123` (KSR-0881). Login otomatis membuat data seed.

Uji browser otomatis memakai CDP dengan skrip di `tools/uji/` (`cdp.mjs` driver bebas dependensi: `goto`, `reload`, `wait`, `eval`, `shot`, `inject`; `gen-murni.py` dan `gen-lanjutan.py` menyusun langkah ujinya). Cara pakai ada di `tools/uji/README.md`. Chrome dijalankan headless dengan `--remote-debugging-port=9333`.

## 6. Kontrak yang harus dijaga

- **Kunci localStorage sama di kedua varian**: `kasir_users`, `kasir_session`, `kasir_products`, `kasir_categories`, `kasir_transactions`, `kasir_stock_movements`, `kasir_settings`, `kasir_activity`, `kasir_holds`, `kasir_shifts`.
- **Titik ganti backend**: hanya `versi-lanjutan/src/lib/api.js` (semua fungsi `async`) dan `versi-murni/assets/js/product-store.js`.
- **Token desain**: indigo `#4F46E5`, sidebar `#312E81`, amber `#F59E0B`, hijau `#22C55E`, merah `#EF4444`, biru `#3B82F6`; Poppins untuk judul, Inter untuk isi; teks isi minimal 14 px.
- **Aset merek**: `brand/logo-symbol@1x/@2x/@3x.png` (dipakai sidebar & login) disalin ke `versi-murni/assets/img/` dan `versi-lanjutan/public/brand/`; berkas lama `brahamart-mark.png` dan `Brahamart_keranjang-removebg-preview.png` tidak dipakai UI lagi.
- **Format nomor**: transaksi `TRX-YYYYMMDD-NNNN`, staf `KSR-0881` / `ADM-0101`.

## 7. Jebakan yang sudah ditemui (jangan diulang)

1. `crypto.subtle` tidak tersedia pada `file://` di sebagian peramban → selalu pakai server (localhost).
2. CSS cetak `body * { visibility: hidden }` hanya menampilkan `.print-area`; halaman Laporan pernah tercetak kosong karena elemennya tidak diberi kelas itu.
3. Chrome menyimpan CSS lama saat diuji dengan `python -m http.server` → pakai `Page.reload {ignoreCache:true}` sebelum mengukur ulang.
4. Data uji menempel di `localStorage` (mis. nama toko "Brahamart React Test"); bersihkan sebelum mengambil tangkapan layar untuk laporan.
5. `npm install` perlu izin postinstall `esbuild`; build tetap berjalan karena biner platform `@esbuild/win32-x64` terpasang.
6. Jangan menaruh listener `window.addEventListener('storage', …)` di dalam `forEach` (bug asli yang ditemukan di `cashier.js`).
7. Uji CDP: `[role=dialog]` bisa menangkap dialog struk yang masih terbuka dari langkah sebelumnya karena navigasi hash tidak memuat ulang halaman. Paksa muat ulang dengan query berbeda (`http://127.0.0.1:8125/?r=n#/kasir`) dan pilih dialog berdasarkan judulnya, bukan `querySelector('[role=dialog]')`.
8. `getSession()` sengaja **tidak** memperpanjang umur sesi; hanya `touchSession()` yang memperpanjang, dan itu dipanggil dari efek aktivitas di `App.jsx`. Jangan menambah perpanjangan lain tanpa memeriksa timer idle.
9. Diskon item dihitung per baris (`Math.round`) seperti `cashier.js`: nominal per unit × qty, persen dari subtotal baris. Jangan menghitung ulang dari total transaksi, karena hasilnya bisa selisih Rp 1 dari versi-murni.

## 8. Langkah pertama sesi berikutnya

1. ~~Isi matriks bukti 19 FR × 2 varian di `docs/AUDIT.md`.~~ Selesai 18 Nov: 22 skenario, matriks di `docs/AUDIT.md` §5.
2. ~~Keputusan produk: lanjut ke Supabase.~~ Dilanjutkan 18 Nov: `supabase/` (schema, policies, functions, seed) + `src/lib/api-supabase.js` sudah ada dan teruji 71 pemeriksaan lokal. Yang belum: membuat proyek Supabase, menjalankan keempat skrip, mengisi `.env.local`, lalu `VITE_DATA_BACKEND=supabase` dan uji ulang 24 skenario lewat jalur jaringan.
3. ~~Buat dua Edge Function yang memegang service_role~~ Ditulis 18 Nov: `supabase/functions/admin-create-user` dan `admin-reset-password` sudah tersambung ke `api-supabase.js`; tinggal `supabase functions deploy` setelah proyek ada.
4. ~~Lengkapi dua hal administratif: tautan Figma dan URL deploy~~ Selesai 18 Nov: Figma di README + `docs/design.md` §6, situs live <https://minimarket.axtra.tech/#/login> (VPS rekan, hosting sementara). Catatan: build yang terpasang di VPS masih `index-BsEZSRBW.js` (build 17 Nov); unggah ulang `dist/` setelah perubahan berikutnya.
5. Opsional: foto produk di versi-lanjutan (paritas dengan versi-murni), foto profil di topbar, dialog konfirmasi sebelum F9 membatalkan transaksi.
6. ~~Regenerasi PDF SRS~~ Selesai 18 Nov: `docs/SRS Website Sistem Kasir Minimarket Sederhana v1.8.pdf` (29 halaman, 1,9 MB). Berkas v1.6 dan v1.7 dibiarkan sebagai riwayat.
7. Setelah proyek Supabase ada: deploy kedua Edge Function, isi `.env.local`, lalu jalankan ulang `tools/uji/lanjutan-*.json` ke jalur Supabase untuk menggantikan bukti uji lokal.
