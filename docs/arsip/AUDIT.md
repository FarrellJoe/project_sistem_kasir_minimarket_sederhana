# Audit Kode & Kesesuaian SRS — Brahamart POS

Tanggal audit: 15 November 2026
Uji regresi ulang: 18 November 2026 (Tahap 3), acuan SRS 1.6
Objek audit: `versi-murni/` (kode yang ada sebelum restrukturisasi) + `docs/SRS Website Sistem Kasir Minimarket Sederhana.md` (versi 1.2)
Metode: pembacaan kode, `node --check` pada 13 berkas JS, validasi struktur HTML dengan parser, uji fungsional di Chrome (lewat CDP) pada 9 halaman, dan pencocokan perilaku dengan SRS.

## 1. Putusan Umum

Kode **sudah rapi untuk ukuran proyek tanpa build tool**. Strukturnya konsisten, tidak ada kesalahan sintaks, tidak ada HTML cacat, dan pemisahan tanggung jawabnya jelas:

| Lapisan | Berkas | Peran |
| --- | --- | --- |
| Akses penyimpanan | `assets/js/storage.js`, `product-store.js`, `settings-store.js` | satu pintu ke `localStorage`, termasuk rollback transaksi dan penyesuaian stok |
| Autentikasi & sesi | `assets/js/auth.js` | login, kunci percobaan, idle timeout 30 menit, `requireAuth(roles)` |
| Halaman | satu berkas JS per halaman (13 total) | render + event, dibungkus IIFE dan `'use strict'` |
| Gaya | sembilan berkas CSS per modul | tidak ada CSS framework, token warna lewat variabel |

Ukuran kode: 6.293 baris JS, 2.169 baris CSS, 1.345 baris HTML (10 halaman).

Yang benar-benar baik dan jarang ditemui pada proyek sekelas ini:

- Semua JS memakai IIFE + `'use strict'`, tanpa variabel global yang bocor (kecuali objek yang memang diekspos: `DB`, `Auth`, `ProductStore`, `SettingsStore`).
- `escapeHTML()` dipakai konsisten sebelum `innerHTML` (mis. `cashier.js`, `products.js`, `users.js`), jadi jalur XSS utama tertutup.
- `ProductStore.commitSale()` mengambil snapshot `localStorage` sebelum menulis produk, stok, dan transaksi, lalu memulihkannya bila salah satu penulisan gagal (`product-store.js:92-147`). Ini pengganti transaksi database yang jujur.
- Stok opname memakai pola *compare-and-set* (`expectedStock`), sehingga penyesuaian dari tab lain tidak menimpa data basi (`product-store.js:266`).
- Validasi tidak hanya di form: rentang harga/stok, tipe bilangan bulat, dan panjang teks diperiksa lagi di lapisan store.
- Semua halaman yang dirender JS memberi fokus ke `<main>` setelah navigasi, dan dialog memakai `<dialog>` native.

## 2. Temuan yang Sudah Diperbaiki

| # | Temuan | Lokasi sebelum perbaikan | Perbaikan | Verifikasi |
| --- | --- | --- | --- | --- |
| 1 | Produk stok 0 hilang dari pencarian kasir sehingga muncul "Produk tidak ditemukan" | `cashier.js:11` (`.filter(p => p.isActive && p.stock > 0)`) | Filter stok dihapus; baris hasil pencarian menampilkan label merah "Stok habis", diurutkan setelah produk tersedia, dan klik/pindai memunculkan pesan "<nama> sedang habis." | Cari "gula" → baris muncul dengan label "Stok habis"; pindai `89933441` → toast "Gula Pasir Gulaku 1kg sedang habis." |
| 2 | ID Kasir tampil angka `2`, bukan format desain `KSR-0881` | `cashier.js:665` (`session.userId`) | Ditambah atribut `staffCode` pada data pengguna (`storage.js`), seed `KSR-0881`/`ADM-0101`, migrasi otomatis untuk data lama, pembuatan kode berurutan untuk pengguna baru, dan tampilan kode di tabel Pengguna | Halaman Kasir menampilkan `KSR-0881` (kasir) dan `ADM-0101` (admin); pengguna baru mendapat `KSR-0882` dan bisa login |
| 3 | Kotak akun demo masih ada di halaman login | `login.html:83-88` | Dihapus, diganti satu kalimat arahan menghubungi Admin; aturan CSS `.demo-hint` → `.login__note`; kredensial dipindah ke README | `document.querySelector('.demo-hint')` → tidak ada |
| 4 | Shortcut keyboard berjalan tetapi SRS menyebutnya ditunda | `cashier.js:804-879` vs SRS 1.2 (1.2 & 7.7) | SRS diperbarui: Bab 8.4 mendaftar seluruh pintasan, dan dua tempat yang menyebut "ditunda" diberi rujukan | Uji F1/F4/F9/Enter berfungsi |
| 5 | Nama field kode berbahasa Inggris, SRS berbahasa Indonesia | seluruh berkas JS | SRS Bab 8.2 memuat tabel pemetaan lengkap per entitas (users, products, transactions, dst.) | Tabel diturunkan dari bentuk objek nyata di `localStorage` |
| 6 | Password SHA-256 tanpa salt, pembatasan peran hanya di browser | `storage.js:46-52`, `auth.js:176-203` | Tidak diubah (memang batas versi ini); SRS Bab 8.3 mendokumentasikan batasan, dampak, dan rencana perbaikannya | — |
| 7 | **Bug:** listener `storage` terjebak di dalam `forEach` tombol shortcut, sehingga terdaftar N kali (atau nol kali bila tidak ada tombol) | `cashier.js:811-825` | Ditutup di luar `forEach`, ditambah penanganan perubahan `KEYS.products` agar daftar produk cepat ikut menyegarkan | Tidak ada error; listener tunggal |
| 8 | Label kartu "Stok Habis" menulis "Tidak dapat discan kasir" — tidak lagi benar setelah perbaikan #1 | `products.js:99` | Diganti "Tidak dapat ditambahkan ke keranjang" | Teks kartu berubah |
| 9 | Nama merek tidak konsisten: "Brahmart" di halaman login vs "Brahamart" di seluruh halaman dan SRS | `login.html:25` | Diseragamkan menjadi "Brahamart" | — |

## 3. Temuan Terbuka (belum diubah)

Diurutkan berdasarkan dampak.

| # | Temuan | Bukti | Dampak | Saran |
| --- | --- | --- | --- | --- |
| A | ~~Ukuran teks di bawah standar desain~~ **Sudah diperbaiki** | 371 deklarasi `font-size` 8–13 px pada 9 berkas CSS | NFR-01 dan `design.md` §3 mewajibkan minimal 14 px | Seluruh deklarasi dinaikkan ke 14 px, kontrol form diberi `font-size: 14px` eksplisit (sebelumnya jatuh ke default peramban 13,3 px), lalu diverifikasi: 0 elemen teks < 13,5 px dan 0 teks terpotong di halaman Kasir, Produk, Riwayat, Laporan, Pengguna, Dashboard |
| B | Item dengan stok habis tetap bisa diklik (sengaja, agar muncul pesan), tetapi `role="option"` + `aria-disabled="true"` pada elemen yang masih menerima klik adalah kombinasi yang membingungkan pembaca layar | `cashier.js` `renderSearchResults()` | Aksesibilitas | Ganti menjadi `role="option"` tanpa `aria-disabled`, atau tampilkan sebagai grup terpisah "Stok habis" |
| C | `commitSale()` menolak transaksi bila `salePrice` produk berubah sejak item masuk keranjang (`code: 'changed'`), sehingga kasir harus mengulang transaksi | `product-store.js:85-87` | Alur kasir terhenti tanpa penjelasan rinci | Tampilkan nama produk + harga lama/baru pada pesan, atau perbarui harga otomatis dengan notifikasi |
| D | Pencarian kasir memuat seluruh produk aktif ke memori tanpa pagination | `cashier.js:9-23` | NFR-02 menargetkan 5.000 produk; pada jumlah itu render hasil pencarian akan lambat | Batasi 20 hasil teratas, atau pindahkan pencarian ke indeks |
| E | 26 berkas memakai CRLF, 6 berkas memakai LF | pemindaian byte | Diff Git berisik | Tambahkan `.gitattributes` dengan `* text=auto eol=lf` |
| F | Belum ada pengujian otomatis, linter, atau formatter | — | Regresi hanya tertangkap manual | Tambahkan `package.json` dengan `eslint` + `prettier` (opsional, tidak wajib untuk tugas) |
| G | Ekspor PDF laporan memakai `window.print()` pada dokumen terpisah, bukan jsPDF; hasilnya bergantung dialog cetak browser | `reports.js` | Cocok untuk cetak, kurang cocok untuk lampiran digital | Tidak masalah untuk lingkup tugas; catat di README |
| H | Tidak ada `createdAt` pada produk seed dan tidak ada `lastLoginAt` sampai login pertama | data seed | Kolom "Login terakhir" menampilkan "Belum tercatat" | Boleh dibiarkan; sudah sesuai mockup |

## 4. Hasil Uji Fungsional (Chrome, viewport 1440×900)

| Halaman | Yang diuji | Hasil |
| --- | --- | --- |
| Login | login valid (admin & kasir), pesan error, kotak demo hilang | Lulus |
| Kasir | cari nama, pindai barcode, produk habis, qty +/−, diskon, bayar kurang, bayar pas, struk, stok berkurang, riwayat stok | Lulus (total Rp 11.000, bayar Rp 20.000 → kembalian Rp 9.000; stok Aqua 8 → 6) |
| Dashboard | kartu ringkasan, grafik 7 hari, stok menipis | Lulus |
| Produk | daftar, pencarian, tambah produk, kode duplikat ditolak, simpan | Lulus |
| Stok | daftar, alasan wajib, tinjau, simpan (+5), kartu stok | Lulus (119 → 124, mutasi tercatat) |
| Riwayat | daftar, detail lewat URL `?id=`, void alasan wajib, stok kembali | Lulus (status `dibatalkan`, Aqua 6 → 8) |
| Laporan | filter periode, ringkasan, transaksi void tidak dihitung, ekspor CSV | Lulus (blob `text/csv` 682 byte) |
| Pengguna | daftar, kode staf, tambah pengguna, login akun baru | Lulus |
| Pengaturan | muat nilai, simpan, persistensi | Lulus |
| Otorisasi | Kasir membuka `laporan.html` dan `pengaturan.html` | Dialihkan ke `kasir.html` |
| Galat JS | `window.onerror` + `unhandledrejection` di semua halaman | Tidak ada |
| versi-lanjutan (React) | login, kasir (2 item, Rp 6.500, bayar Rp 20.000, kembalian Rp 13.500), transaksi tersimpan `TRX-20261115-0001`, stok Indomie 120→119, produk baru, penyesuaian stok 0→5, void (status `dibatalkan`, stok 119→120), ekspor CSV (`text/csv` 246 byte), tambah pengguna (`KSR-0882`), simpan pengaturan, kasir dialihkan dari `#/laporan` ke `#/kasir`, `npm run build` sukses | Lulus, nol error JS |

## 5. Matriks Bukti Uji Regresi — 18 November 2026

Uji regresi formal Tahap 3: skenario SRS 7.5 (TC-01…TC-12) ditambah butir FR/NFR yang belum tercakup, dijalankan di **kedua** varian pada data bersih.

### 5.1 Lingkungan uji

| Butir | Nilai |
| --- | --- |
| Peramban | Chrome 157.0.8103.79, headless, viewport 1440×900, CDP port 9333 |
| versi-murni | `python -m http.server 8000` → `http://127.0.0.1:8000` |
| versi-lanjutan | `vite build` (vite 5.4.21, 2422 modul, 13,14 dtk) → `dist/` disajikan `python -m http.server 8125` |
| Data awal | `localStorage` dibersihkan; seed dibuat ulang (9 produk, 2 akun) |
| Akun | `admin`/`admin123` (ADM-0101), `kasir`/`kasir123` (KSR-0881) |
| Asersi | Nilai di lapisan data (`localStorage`) dan tampilan (DOM) sekaligus, bukan teks UI saja |
| Penangkap galat | `window.onerror` + `unhandledrejection` aktif di setiap halaman |
| Hasil | versi-murni **25/25 asersi lulus**, versi-lanjutan **24/24 asersi lulus**, 0 error JS |

### 5.2 Matriks per skenario

| ID | Skenario (SRS 7.5 / FR) | versi-murni | versi-lanjutan | Bukti yang dicatat |
| --- | --- | --- | --- | --- |
| TC-01 | Login kredensial valid dan tidak valid (FR-01) | Lulus | Lulus | Murni: `{ok:false, code:'invalid'}` untuk password salah, percobaan tercatat (count 1), lalu `{ok:true}` dengan sesi `ADM-0101`, `lastLoginAt` terisi, catatan percobaan dihapus. React: tetap di `#/login`, percobaan tercatat, login benar mendarat di `#/dashboard` dengan sesi `ADM-0101` |
| TC-01b | Akun nonaktif ditolak (FR-01) | Lulus | Lulus | Kasir dinonaktifkan di `kasir_users` → murni `{ok:false, code:'inactive'}`; React tetap di `#/login` dengan pesan "Akun tidak aktif". Setelah diaktifkan kembali, kasir masuk ke `#/kasir` |
| TC-02 | Kasir membuka halaman Admin (FR-01, SRS 7.1) | Lulus | Lulus | Kasir membuka laporan, pengguna, pengaturan → murni dialihkan ke `/kasir.html` (3/3); React dialihkan ke `#/kasir` (3/3) |
| TC-03 | Tambah barang dengan kode duplikat (FR-02) | Lulus | Lulus | Kode `SKU-89912345` (sudah ada) → murni pesan "Kode barang sudah digunakan. Periksa kembali kolom yang ditandai." dan jumlah produk tetap 9; React toast "Kode barang sudah digunakan." dan jumlah tetap 9 |
| TC-04 | Tambah barang ke keranjang lewat kode (FR-04) | Lulus | Lulus | Barcode `89912345` → 1 baris Indomie, subtotal Rp 3.000; qty 4 → Rp 12.000 (kedua varian) |
| TC-05 | Total Rp 15.500, bayar Rp 20.000 (FR-05) | Lulus | Lulus | 3 item (Roti 6.000 + Chitato 5.500 + Aqua 4.000): total Rp 15.500 di ringkasan, dialog pembayaran, dan struk; kembalian Rp 4.500 di ketiga tempat. React menyimpan `total: 15500` pada transaksi |
| TC-06 | Bayar kurang dari total (FR-05) | Lulus | Lulus | Bayar Rp 20.000 untuk total Rp 32.000 → murni dialog tetap terbuka, pesan "Uang diterima kurang Rp 12.000.", 0 transaksi; React toast pesan sama, 0 transaksi |
| TC-07 | Qty melebihi stok (FR-04) | Lulus | Lulus | Aqua stok 8, tombol + ditekan 9× → murni berhenti di qty 8 dengan toast "Stok produk tidak mencukupi."; React qty terkunci di 8. Subtotal keduanya Rp 32.000, stok tidak berubah |
| TC-08 | Stok berkurang sesuai qty (FR-06) | Lulus | Lulus | Simpan transaksi 3 item: Aqua 8→7, Roti 15→14, Chitato 24→23 (kedua varian) |
| TC-09 | Cari transaksi berdasarkan nomor (FR-07) | Lulus | Lulus | Cari `TRX-20261118-0001` → tepat 1 baris; murni halaman detail menampilkan nomor dan status "Selesai"; React dialog menampilkan 3 baris item dan Total Rp 15.500 |
| TC-10 | Laporan periode tertentu (FR-08) | Lulus | Lulus | Laporan "Hari Ini" memuat Rp 15.500 pada kedua varian |
| TC-10b | Transaksi void tidak dihitung (FR-17) | Lulus | Lulus | Setelah void, Rp 15.500 tidak lagi muncul di laporan (kedua varian) |
| TC-11 | Void transaksi (FR-17) | Lulus | Lulus | Alasan "Uji regresi pembatalan" → status `dibatalkan` dan alasan tersimpan; stok kembali 7→8, 14→15, 23→24. Murni lewat dialog alasan + dialog konfirmasi; React satu dialog, toast "Transaksi dibatalkan dan stok dikembalikan." |
| TC-12 | Kegagalan saat simpan transaksi (NFR-04) | Lulus | Lulus | `localStorage.setItem` untuk `kasir_transactions` disuntik gagal: murni `commitSale` melempar "simulasi penyimpanan gagal", stok Indomie tetap 120, jumlah transaksi tetap 1, 0 mutasi stok liar; React toast "Transaksi tidak tersimpan. Periksa ruang penyimpanan browser.", stok dan jumlah transaksi tidak berubah |
| FR-09 | Admin terakhir / akun sendiri dilindungi (FR-09) | Lulus | Lulus | Murni: tombol "Nonaktif" pada akun sendiri membuka dialog "Akun Admin Dilindungi" dengan pesan "Anda tidak dapat menonaktifkan akun sendiri.", admin tetap aktif. React: tombol "Nonaktifkan" akun sendiri `disabled` dengan `title` "Tidak dapat menonaktifkan akun sendiri", tombol akun kasir tetap aktif. Guard lapisan layanan ada di `users.js` dan `lib/api.js` (`toggleUser`) |
| FR-10 | Penyesuaian stok wajib alasan (FR-10) | Lulus | Lulus | Murni: tombol "Tinjau Penyesuaian" terkunci tanpa alasan; setelah alasan dipilih, Indomie 120→125 dan kartu stok tercatat. React: simpan ditolak dengan "Alasan penyesuaian wajib dipilih.", stok tetap 0; setelah alasan dipilih, Gula 0→5 |
| FR-11 | Pengaturan toko (FR-11) | Lulus | Lulus | Nama toko diubah → tersimpan di `kasir_settings`, lalu dikembalikan ke nilai semula (kedua varian) |
| FR-14 | Diskon >10% perlu persetujuan Admin (FR-14) | Lulus | Lulus | Diskon 20% pada plastik Rp 500: murni menampilkan isian username/password Admin dan dialog tidak tertutup (subtotal tetap Rp 500); React menampilkan 1 kolom password dan "Total setelah diskon Rp 400". Setelah `admin`/`admin123` dimasukkan: total Rp 400 (kedua varian) |
| FR-16 | Cetak struk lewat browser (FR-16) | Lulus | Lulus | Murni: dialog struk terbuka, `#receipt-paper` berukuran 80 mm, aturan `@media print` untuk `#receipt-paper` ada. React: `.print-area` memuat 3 baris item + Subtotal Rp 15.500, tombol "Cetak ulang" ada, aturan `@media print` untuk `.print-area` ada |
| FR-18 | Ekspor laporan CSV (FR-18) | Lulus | Lulus | Berkas terunduh: murni `text/csv;charset=utf-8` 811 byte; React `text/csv;charset=utf-8` 364 byte. Beda ukuran karena kolom yang diekspor berbeda, bukan kegagalan |
| FR-19 | Profil sendiri + ganti password (FR-19) | Lulus | Lulus | Murni: tab "Profil Saya" memuat `#profile-form` dan `#profile-password-form`. React: rute `#/profil` memuat field nama dan 3 kolom password |
| NFR-01 | Tipografi ≥14 px, tanpa galat JS | Lulus | Lulus | Dashboard kedua varian: 0 elemen bertekstur teks dengan `font-size` < 13,5 px; grafik SVG ter-render; 0 entri `window.onerror`/`unhandledrejection` sepanjang rangkaian uji |

### 5.3 Catatan paritas dari hasil uji

Ketiga selisih di bawah disengaja dan tidak mengubah hasil akhir:

1. **Qty melebihi stok.** versi-murni menampilkan toast "Stok produk tidak mencukupi."; versi-lanjutan mengunci qty di batas stok tanpa pesan (`setQuantity` memakai `Math.min`). Keduanya mencegah qty > stok.
2. **Proteksi akun sendiri (FR-09).** versi-murni memakai dialog proteksi, versi-lanjutan menonaktifkan tombolnya. Murni memberi penjelasan, React mencegah sebelum diklik; guard lapisan layanan ada di kedua varian.
3. **Kolom ekspor CSV** berbeda jumlah (811 vs 364 byte), sehingga berkas tidak identik.

Catatan proses: pada percobaan pertama, TC-11 versi-lanjutan gagal karena skrip uji memilih tombol `type="submit"` yang salah (dialog detail punya dua tombol submit). Setelah pemilih diarahkan ke tombol "Ya, batalkan", skenario lulus dengan status `dibatalkan` dan stok kembali. Kegagalan itu ada di skrip uji, bukan di aplikasi.

## 6. Kesimpulan

Tidak ada temuan yang membuat sistem gagal berjalan. Enam temuan yang dilaporkan semuanya terkonfirmasi dan sudah diperbaiki, ditambah tiga temuan lain (satu di antaranya bug listener yang nyata) dan satu ketidaksesuaian dokumentasi. Temuan A (ukuran teks) yang dulu paling perlu keputusan sudah ditutup: seluruh deklarasi dinaikkan ke ambang 14 px dan diukur ulang.

Uji regresi 18 November 2026 menutup Tahap 3: 22 skenario (TC-01…TC-12, FR-09, FR-10, FR-11, FR-14, FR-16, FR-18, FR-19, NFR-01) lulus di kedua varian tanpa error JS. Sisa pekerjaan bersifat administratif, bukan teknis: tautan berkas Figma, URL deploy statis, dan keputusan apakah proyek dilanjutkan ke backend Supabase (SRS Bab 6 dan 8.7).
