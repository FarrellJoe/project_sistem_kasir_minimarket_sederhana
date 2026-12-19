# Brahamart

Software Requirements Specification

Website Sistem Kasir Minimarket Sederhana

**18 Desember 2026**

Web Based Programming  ·  Sistem Informasi  ·  SATU University

| Identitas | Keterangan |
| --- | --- |
| Penyusun | Jonathan Farrell Abraham |
| NIM | 2910013263 |
| Dosen pengampu | HAERUL, S.Kom., M.Kom. |
| Acuan implementasi | React · GitHub Pages · commit 84de951 |
| Acuan antarmuka | 12 layar utama dan 114 skenario interaktif |

[Buka website](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/)   ·   [Daftar isi Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=100-2)   ·   [Kode sumber](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97)

<!-- halaman -->

## 00 · Panduan membaca

Gunakan matriks kebutuhan untuk menelusuri fitur hingga pengujian. Untuk memeriksa rancangan, buka kode layar atau tautan skenario pada lampiran.

| Bab | Isi | Halaman |
| --- | --- | --- |
| 01 | Konteks dan hak akses | 3–4 |
| 02 | Kebutuhan fungsional | 5–6 |
| 03 | Deskripsi use case | 7–17 |
| 04 | Aturan bisnis | 18–19 |
| 05 | Diagram UML dan ERD | 20–28 |
| 06 | Arsitektur, data dan antarmuka | 29–31 |
| 07 | Skenario penerimaan dan mutu | 32–39 |
| 08 | Bukti dan rujukan | 40–41 |
| 09 | Indeks skenario Figma | 42–46 |

### Cakupan yang diverifikasi

| Artefak | Isi |
| --- | --- |
| Spesifikasi | 21 kebutuhan fungsional dan 10 kriteria mutu. |
| Model | 22 use case, 8 diagram UML dan 1 ERD. |
| Penerimaan | 47 skenario, disertai bukti regresi terpisah. |
| Desain | 12 layar, 5 indeks skenario, 114 kondisi dan satu daftar isi. |

> Jika suatu contoh Figma berbeda dari aplikasi yang dipublikasikan, perilaku commit 84de951 menjadi rujukan untuk pengujian.

<!-- halaman -->

## 01 · Tujuan dan batas sistem

Brahamart membantu petugas minimarket mencatat penjualan dan mengendalikan persediaan. Dokumen ini menetapkan perilaku yang dapat diperiksa oleh dosen, pengembang dan penguji pada versi React yang diterbitkan di GitHub Pages.

### Ruang lingkup

Satu toko, satu profil browser dan dua peran. Admin mengelola katalog, stok, akun, laporan dan pengaturan. Admin juga dapat melayani pembelian. Kasir melayani pembelian, membaca katalog dan persediaan serta melihat transaksi miliknya.

### Batas penerapan

QRIS dan Debit/Transfer dicatat manual. Aplikasi tidak memverifikasi dana, mengirim perintah refund, mengelola pemasok, melakukan retur parsial, menyinkronkan cabang, menahan transaksi atau menutup shift. Label shift mengikuti jam perangkat. Pagi sebelum pukul 12, siang hingga sebelum pukul 18, lalu malam. Terminal juga menampilkan jumlah struk hari ini yang tidak dibatalkan.

Versi HTML murni di [/murni/](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/murni/) merupakan implementasi pembanding. Adapter Supabase tersedia sebagai opsi terpisah. Kriteria dokumen ini mengacu pada bundle lokal React. Tidak ada asumsi bahwa kedua implementasi identik.

### Cara memeriksa sistem

Gunakan akun Kasir untuk mencatat penjualan. Cocokkan jumlah pada struk dengan detail di Riwayat, lalu masuk sebagai Admin untuk memeriksa mutasi stok dan laporan pada periode yang sama. Gunakan peramban dan profil yang sama agar data tetap tersedia.

> Bab 08 membedakan skenario penerimaan yang direncanakan dari hasil pengujian yang sudah tercatat.

<!-- halaman -->

## 01 · Aktor dan hak akses

Masuk melalui [alamat utama](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/). Router menggunakan fragmen URL. Rute privat menunggu pembacaan sesi. Jika peran tidak sesuai, aplikasi mengarahkan pengguna ke halaman awal perannya.

| Halaman | Admin | Kasir |
| --- | --- | --- |
| [Login](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/login) | Masuk dan keluar | Masuk dan keluar |
| [Dashboard](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/dashboard) | Ringkasan toko | Tidak tersedia |
| [Kasir](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/kasir) | Transaksi dan diskon | Transaksi dengan persetujuan diskon bersyarat |
| [Produk](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/produk) | Kelola barang dan kategori | Baca, cari dan filter |
| [Stok](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/stok) | Baca dan sesuaikan | Baca saldo dan mutasi |
| [Riwayat](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/riwayat) | Semua transaksi, cetak dan void | Transaksi sendiri dan cetak |
| [Laporan](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/laporan) | Rekap dan ekspor | Tidak tersedia |
| [Pengguna](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/pengguna) | Akun, status dan reset | Tidak tersedia |
| [Pengaturan](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/pengaturan) | Konfigurasi dan cadangan | Tidak tersedia |
| [Profil](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/#/profil) | Akun sendiri | Akun sendiri |

### Cara membaca spesifikasi

FR adalah kebutuhan fungsional, UC adalah alur penggunaan, TC adalah skenario penerimaan, dan NFR adalah kriteria mutu. Kode pendek seperti P4 atau R9 adalah frame Figma. Satu skenario dapat menguji beberapa aturan. Setiap kode uji mengacu pada satu atau lebih kebutuhan.

### Batas hak akses lokal

Menu dan rute mengikuti peran pada antarmuka. Data tersimpan di browser yang sama, sehingga pembatasan layar tidak menjamin isolasi data dari orang yang memiliki akses ke perangkat atau penyimpanan browser.

<!-- halaman -->

## 02 · Operasi utama

Matriks keterlacakan. Angka dalam kolom UC dan TC mengikuti nomor pada bab 03 dan 07. Nomor layar membuka frame utama di Figma.

| ID | Kebutuhan dan cakupan | UC | TC | Layar |
| --- | --- | --- | --- | --- |
| FR-01 | **Autentikasi dan sesi**. Masuk dengan username atau email, keluar dan akhiri sesi tidak aktif. | 01 | 01, 02, 13 | [01](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-473) |
| FR-02 | **Produk dan kategori**. Kelola produk, status dan kategori. Lindungi data yang dirujuk. | 03, 04 | 03, 15, 16, 17, 18 | [06](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-675) |
| FR-03 | **Ketersediaan**. Cari produk, lihat stok dan filter status. | 05 | 19 | [06](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-675) [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) |
| FR-04 | **Keranjang**. Pindai, cari, ubah kuantitas, hapus atau batalkan. | 07 | 04, 07, 20, 21 | [03](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=95-2) |
| FR-05 | **Perhitungan**. Hitung diskon, total, uang yang diterima dan kembalian. | 08, 09 | 05, 06, 22, 23 | [03](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=95-2) [04](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-2) |
| FR-06 | **Pencatatan penjualan**. Periksa kembali produk, kurangi stok dan catat mutasi. | 10 | 08, 12, 24 | [04](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-2) [05](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-239) |
| FR-07 | **Riwayat**. Simpan transaksi, cari, saring dan tampilkan detail sesuai peran. | 12 | 09, 25 | [08](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1279) |
| FR-08 | **Rekap penjualan**. Hitung penjualan selesai per periode, kasir dan kategori. | 14 | 10, 26, 27 | [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) |
| FR-09 | **Administrasi pengguna**. Tambah, ubah, aktifkan, nonaktifkan dan reset password. | 16, 17 | 28, 29, 30 | [10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1601) |
| FR-10 | **Penyesuaian stok**. Tambah, kurangi atau koreksi stok dengan alasan. | 06 | 31, 32 | [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) |

> Rujukan skenario Figma yang lebih rinci tersedia pada setiap TC.

<!-- halaman -->

## 02 · Kontrol dan pemulihan

Matriks keterlacakan. Angka dalam kolom UC dan TC mengikuti nomor pada bab 03 dan 07. Nomor layar membuka frame utama di Figma.

| ID | Kebutuhan dan cakupan | UC | TC | Layar |
| --- | --- | --- | --- | --- |
| FR-11 | **Pengaturan toko**. Kelola identitas, struk, pajak, pembulatan, minimum dan metode. | 18 | 33, 34 | [11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1765) |
| FR-12 | **Dashboard**. Pantau indikator harian, tren dan produk terlaris. | 02 | 14, 35 | [02](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-506) |
| FR-13 | **Peringatan stok**. Bedakan stok aman, menipis dan habis. | 02, 05 | 19, 35 | [02](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-506) [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) |
| FR-14 | **Diskon**. Terapkan diskon item dan transaksi serta persetujuan bersyarat. | 08 | 22, 36, 37 | [03](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=95-2) |
| FR-15 | **Metode pembayaran**. Catat Tunai, QRIS atau Debit/Transfer. | 09 | 05, 06, 38 | [03](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=95-2) [04](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-2) |
| FR-16 | **Struk**. Tampilkan, cetak dan cetak ulang dari riwayat. | 11, 12 | 39 | [05](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-239) [08](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1279) |
| FR-17 | **Void**. Batalkan penjualan tersimpan, pulihkan stok dan kecualikan dari rekap. | 13 | 11, 40 | [08](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1279) |
| FR-18 | **Ekspor laporan**. Unduh laporan CSV atau PDF sesuai filter. | 15 | 41 | [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) |
| FR-19 | **Profil pribadi**. Perbarui identitas, foto dan password sendiri. | 20, 21 | 42, 43, 44 | [12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1918) |
| FR-20 | **Cadangan**. Unduh data toko dalam JSON dan produk dalam CSV. | 19 | 45 | [11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1765) |
| FR-21 | **Pemulihan tampilan**. Tampilkan status pemuatan dan opsi coba lagi saat data awal gagal. | 22 | 46, 47 | [02](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-506) [06](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-675) [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) [08](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1279) [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) [10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1601) [11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1765) [12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1918) |

> FR-20 dan FR-21 memisahkan cadangan dan pemulihan tampilan agar keduanya dapat diuji secara mandiri.

<!-- halaman -->

## 03 · Akses dan pemantauan

### UC-01 · Masuk dan mengakhiri sesi

**FR-01**  /  Admin dan Kasir · akun tersedia

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Isi username atau email dan password, lalu pilih Masuk. Sistem memeriksa batas percobaan, hash dan status akun. Admin masuk ke Dashboard, Kasir ke Kasir. Keluar menghapus sesi. |
| Alternatif | Kolom wajib, kredensial salah, akun nonaktif atau terkunci menghentikan login. Lima kegagalan mengunci identitas selama lima menit. Tanpa sesi, rute terlindung mengarah ke Login. |
| Hasil | Sesi menyimpan identitas, peran dan waktu kedaluwarsa. Aktivitas memperpanjang sesi. Setelah 30 menit diam, pemeriksaan berkala setiap 15 detik mengakhiri akses. |

### UC-02 · Membaca Dashboard

**FR-12, FR-13**  /  Admin · sesi aktif

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Tinjau omzet, jumlah transaksi, unit dan estimasi laba hari ini. Bandingkan omzet tujuh hari dan daftar produk terlaris. Buka Stok untuk memeriksa produk yang perlu perhatian. |
| Alternatif | Tanpa transaksi, tampilkan informasi kosong. Hanya produk aktif dengan stok ≤ minimum masuk peringatan. Dashboard menampilkan paling banyak lima peringatan. |
| Hasil | Tidak ada perubahan data. Lima produk terlaris dihitung dari seluruh transaksi yang tidak dibatalkan, bukan hanya transaksi hari ini. |

<!-- halaman -->

## 03 · Produk dan kategori

### UC-03 · Mengelola produk

**FR-02**  /  Admin · kategori tersedia

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih Tambah produk atau ikon pensil. Isi kode, nama, kategori, satuan, harga beli dan jual, stok serta minimum. Simpan. Gunakan konfirmasi untuk mengubah status atau menghapus permanen. |
| Alternatif | Tolak kode duplikat, nilai negatif atau stok pecahan. Produk yang pernah terjual hanya dapat dinonaktifkan. Batal menutup dialog tanpa menyimpan. |
| Hasil | Produk aktif dapat dicari di kasir. Mengubah stok di form produk menulis langsung ke katalog. Gunakan menu Stok bila perubahan memerlukan catatan mutasi. |

### UC-04 · Mengelola kategori

**FR-02**  /  Admin · halaman Produk

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Buka Kategori, isi nama lalu Tambah. Ubah memuat nama ke kolom yang sama. Simpan perubahan atau pilih Hapus pada baris kategori. |
| Alternatif | Nama kosong tidak diproses. Nama ganda atau kategori yang masih digunakan ditolak. Hapus kategori bebas referensi berjalan langsung dari baris. |
| Hasil | Pilihan kategori mengikuti data terbaru. Tidak ada halaman kategori terpisah. |

<!-- halaman -->

## 03 · Persediaan dan mutasi

### UC-05 · Memeriksa persediaan

**FR-03, FR-13**  /  Admin dan Kasir · katalog dapat dibaca

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Cari nama atau kode pada Stok. Pilih Aman, Menipis atau Habis. Baca saldo terendah lebih dahulu dan periksa 20 mutasi terbaru. Pada Produk tersedia pencarian barcode dan filter kategori. |
| Alternatif | Jika tidak ditemukan, ubah pencarian atau filter. Kasir hanya melihat data. Nol berarti habis, nilai positif hingga batas minimum berarti menipis. |
| Hasil | Saldo tetap. Produk, Riwayat dan Pengguna memakai 10 baris per halaman. Pencarian dan filter pada daftar tidak mengubah jumlah barang. |

### UC-06 · Menyesuaikan stok

**FR-10**  /  Admin · produk dipilih

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih Sesuaikan. Tentukan tambah, kurangi atau koreksi. Isi jumlah dan alasan, lalu simpan. Untuk koreksi, masukkan hasil hitung fisik. Catatan opsional dibatasi 240 karakter. |
| Alternatif | Tambah dan kurangi membutuhkan bilangan bulat positif. Koreksi boleh nol. Tolak saldo negatif atau stok awal yang berubah. Muat ulang sebelum mencoba lagi. |
| Hasil | Simpan stok sebelum dan sesudah, selisih bertanda, alasan, catatan, pelaku dan waktu. Alasan mencakup barang masuk, rusak, kedaluwarsa, hasil stock opname dan koreksi input. |

<!-- halaman -->

## 03 · Keranjang dan diskon

### UC-07 · Menyusun keranjang

**FR-04**  /  Admin dan Kasir · terminal terbuka

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pindai atau masukkan kode persis lalu Enter. Untuk nama sebagian pilih hasil. Produk cepat memberi akses hingga empat barang. Pemindaian ulang menambah jumlah. Ubah dengan tombol plus dan minus atau hapus baris. |
| Alternatif | Pencarian menampilkan maksimal delapan kandidat aktif dengan stok tersedia lebih dahulu. Produk habis ditolak. Minus hingga nol menghapus baris. F9 meminta konfirmasi. Esc mempertahankan keranjang. |
| Hasil | Subtotal dan jumlah unit diperbarui. Batal yang dikonfirmasi membersihkan keranjang dan uang diterima tanpa membuat transaksi atau mutasi. |

### UC-08 · Menerapkan diskon

**FR-05, FR-14**  /  Admin dan Kasir · keranjang berisi barang

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih diskon item atau transaksi. Isi nominal atau persen dan periksa pratinjau. Saat Kasir menerapkan nilai positif dengan diskon gabungan di atas 10%, sistem meminta username dan password Admin aktif. |
| Alternatif | Persentase harus 0–100. Nominal item tidak boleh melampaui harga satuan. Nominal transaksi tidak boleh melampaui subtotal neto item. Persetujuan salah menghentikan penerapan. |
| Hasil | Simpan nilai, jenis dan nama penyetuju bila ada. Hapus diskon mengembalikan perhitungan tanpa diskon tersebut. Admin tidak diminta menyetujui ulang. |

<!-- halaman -->

## 03 · Pembayaran dan penyimpanan

### UC-09 · Mengonfirmasi pembayaran

**FR-05, FR-15**  /  Admin dan Kasir · keranjang tidak kosong

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih metode. Untuk tunai isi uang diterima, pilih Uang pas atau nominal cepat. Buka konfirmasi, periksa tagihan lalu pilih Bayar & simpan. QRIS dan Debit/Transfer memerlukan konfirmasi penerimaan manual. |
| Alternatif | Jika uang kurang, tampilkan selisih dan nonaktifkan simpan. F8 memindahkan fokus ke nominal tunai. Kembali mempertahankan belanja. Enter pada tombol mengikuti tombol yang terfokus. |
| Hasil | Untuk nontunai, uang diterima sama dengan total dan kembalian nol. Tidak ada komunikasi dengan penyedia pembayaran. |

### UC-10 · Mencatat penjualan

**FR-06**  /  Admin dan Kasir · pembayaran dikonfirmasi

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Baca produk lagi. Validasi keberadaan, status aktif, harga dan kuantitas. Bentuk nomor transaksi, salin detail, lalu tulis saldo, mutasi penjualan dan transaksi selesai. |
| Alternatif | Perubahan harga atau persediaan membatalkan penyimpanan. Jika penulisan gagal, sistem mencoba memulihkan ketiga nilai awal. Pesan tetap terlihat pada dialog. Periksa riwayat sebelum mengulang. |
| Hasil | Saat berhasil, kosongkan keranjang dan nominal, perbarui data tampilan lalu buka struk. Penurunan stok terjadi pada penyimpanan, bukan saat barang dipindai. |

<!-- halaman -->

## 03 · Struk dan riwayat

### UC-11 · Menyerahkan struk

**FR-16**  /  Admin dan Kasir · transaksi selesai

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Periksa nomor, waktu, kasir, barang, jumlah, potongan, total, metode, pembayaran dan kembalian. Pilih ukuran 58 atau 80 mm lalu Cetak struk. Tutup untuk pelanggan berikutnya. |
| Alternatif | Pembatalan di dialog cetak browser tidak membatalkan penjualan. Untuk salinan berikutnya buka detail Riwayat. |
| Hasil | Cetak memakai fungsi browser. F10 berlaku pada dialog sukses. F2 atau Esc menutupnya. Tidak ada penjualan tambahan. |

### UC-12 · Menelusuri riwayat

**FR-07, FR-16**  /  Admin dan Kasir · sesi aktif

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Cari nomor transaksi atau kasir, atur tanggal, status dan metode. Admin juga dapat menyaring kasir. Buka Detail dan gunakan Cetak ulang bila diperlukan. |
| Alternatif | Kasir hanya melihat transaksi miliknya. Reset menghapus filter. Hasil kosong berbeda dari gagal memuat. Transaksi batal tetap terlihat dengan alasan. |
| Hasil | Detail dan salinan cetak tidak mengubah status, omzet maupun stok. |

<!-- halaman -->

## 03 · Void dan analisis

### UC-13 · Membatalkan penjualan tersimpan

**FR-17**  /  Admin · transaksi selesai ditemukan

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Dari Detail pilih Void transaksi, isi alasan 1–240 karakter lalu Ya, batalkan. Sistem menambahkan kembali kuantitas tiap produk dan mencatat mutasi void. |
| Alternatif | Alasan kosong, transaksi hilang atau sudah dibatalkan ditolak. Batal menutup dialog. Void tidak tersedia bagi Kasir. |
| Hasil | Simpan status dibatalkan, waktu, nama pelaku dan alasan. Transaksi asli bertahan dalam riwayat, tetapi tidak masuk rekap. Pengembalian dana fisik ditangani di luar aplikasi. |

### UC-14 · Menganalisis penjualan

**FR-08**  /  Admin · data transaksi dapat dibaca

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih hari ini, tujuh hari terakhir, bulan ini sampai hari ini atau rentang tanggal. Saring kasir dan kategori. Bandingkan omzet, transaksi, rata-rata, unit, estimasi laba, tren, produk, metode dan rincian. |
| Alternatif | Tanggal awal setelah tanggal akhir meniadakan laporan dan menonaktifkan ekspor. Periode tanpa penjualan menampilkan nilai kosong atau nol. |
| Hasil | Hanya transaksi yang tidak dibatalkan dan memiliki baris sesuai filter dihitung. Filter tidak mengubah data sumber. |

<!-- halaman -->

## 03 · Ekspor dan akun staf

### UC-15 · Mengekspor laporan

**FR-18**  /  Admin · laporan valid

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih Ekspor CSV atau Ekspor PDF. Aplikasi membentuk berkas dari laporan terpilih. Periksa periode, ringkasan dan rincian produk pada hasil unduhan. |
| Alternatif | Tunggu selama pembuatan PDF. Jika rentang tidak valid, perbaiki tanggal. Periksa izin unduhan browser bila berkas tidak muncul. |
| Hasil | Berkas tersimpan melalui browser. Ekspor laporan berbeda dari cadangan di Pengaturan. |

### UC-16 · Mengelola akun

**FR-09**  /  Admin · menu Pengguna

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Tambah atau ubah nama, username tanpa spasi, email atau telepon, peran dan status. Akun baru membutuhkan password minimal delapan karakter dan konfirmasi cocok. Gunakan aksi status untuk mengaktifkan kembali atau menonaktifkan akun. |
| Alternatif | Tolak username atau kontak duplikat, penonaktifan diri dan perubahan yang menghilangkan Admin aktif terakhir. Tidak tersedia penghapusan akun permanen. |
| Hasil | Akun memiliki kode staf dengan awalan ADM atau KSR dan nomor minimal empat digit. Akun nonaktif ditolak saat login berikutnya. Riwayat lama tetap terhubung. |

<!-- halaman -->

## 03 · Reset sandi dan toko

### UC-17 · Mereset password staf

**FR-09**  /  Admin · akun dipilih

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Buka ikon kunci pada baris pengguna. Isi password baru dan konfirmasi, lalu simpan. |
| Alternatif | Tolak password kurang dari delapan karakter atau konfirmasi berbeda. Batal tidak mengganti password. |
| Hasil | Hash baru digunakan saat login berikutnya. Tidak ada pengiriman password melalui email. |

### UC-18 · Mengatur toko

**FR-11**  /  Admin · pengaturan terbuka

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Ubah nama toko, alamat, telepon, footer struk, ukuran kertas, PPN, stok minimum default, pembulatan dan metode pembayaran. Simpan. |
| Alternatif | Nama wajib diisi, PPN 0–100%, minimum bilangan bulat nonnegatif dan sedikitnya satu metode harus aktif. |
| Hasil | Nilai awal demo memakai struk 80 mm, PPN 11%, minimum 10 dan pembulatan nonaktif. Periksa ulang pilihan metode pada terminal yang sudah terbuka. Minimum produk lama tidak diubah massal. |

<!-- halaman -->

## 03 · Cadangan dan profil

### UC-19 · Mengunduh cadangan

**FR-20**  /  Admin · Pengaturan terbuka

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Pilih Unduh backup JSON untuk produk, kategori, transaksi, pengguna dan pengaturan. Pilih Unduh produk CSV untuk daftar barang. |
| Alternatif | Jika unduhan tidak tersedia, periksa izin browser dan ulangi. Tidak tersedia pemulihan otomatis dari berkas. |
| Hasil | JSON lokal dapat memuat hash password. Batasi akses. Sesi, upaya login, mutasi dan log aktivitas tidak termasuk dalam lima kelompok cadangan. |

### UC-20 · Memperbarui profil

**FR-19**  /  Admin dan Kasir · akun sendiri

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Ubah nama, kontak atau foto. Unggah JPG atau PNG hingga 2 MB. Aplikasi memproses foto menjadi persegi 256 piksel. Hapus foto bila perlu lalu simpan profil. |
| Alternatif | Tolak nama kosong, kontak salah atau sudah digunakan, format tidak sesuai, berkas rusak dan kegagalan pemrosesan. |
| Hasil | Identitas terbaru tersimpan. Username dan kode staf tidak dapat diubah lewat Profil Saya. |

<!-- halaman -->

## 03 · Password dan pemulihan

### UC-21 · Mengganti password sendiri

**FR-19**  /  Admin dan Kasir · mengetahui password lama

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Isi password saat ini, password baru minimal delapan karakter dan konfirmasi. Pilih Ganti password. |
| Alternatif | Tolak password saat ini yang salah, nilai baru yang sama dengan nilai lama dan konfirmasi berbeda. |
| Hasil | Hash password berubah. Bila lupa, pengguna meminta Admin melakukan reset. |

### UC-22 · Memulihkan tampilan data

**FR-21**  /  Pengguna sesuai izin halaman · permintaan awal berjalan

| Tahap | Perilaku yang diharapkan |
| --- | --- |
| Alur utama | Tampilkan status pemuatan ketika data utama belum tersedia. Jika gagal, tampilkan pesan dan Coba lagi. Ulangi permintaan yang gagal. |
| Alternatif | Hasil kosong yang sah memakai tampilan kosong, bukan kesalahan jaringan. Pada terminal, kegagalan pencarian produk meminta muat ulang halaman. |
| Hasil | Setelah data berhasil dimuat, pengguna dapat melanjutkan tanpa membuat rekaman bisnis baru. |

<!-- halaman -->

## 04 · Nilai transaksi dan diskon

### Urutan perhitungan

| Besaran | Aturan |
| --- | --- |
| Bruto baris | Harga jual satuan × jumlah unit. Bruto keranjang adalah jumlah semua bruto baris. |
| Diskon item | Nominal dikalikan jumlah unit. Persentase dihitung dari bruto baris lalu dibulatkan ke rupiah terdekat. Potongan dibatasi nilai baris. |
| Subtotal | Bruto keranjang dikurangi seluruh diskon item. |
| Diskon transaksi | Nominal berlaku satu kali. Persentase dihitung dari subtotal setelah diskon item dan dibulatkan ke rupiah terdekat. |
| Persetujuan | 100 × jumlah seluruh diskon ÷ bruto keranjang. Jika bruto nol, gunakan 0%. Kasir memerlukan Admin bila nilai baru positif dan hasil lebih dari 10%. |
| Total | Maksimum antara nol dan subtotal dikurangi diskon transaksi. Bila aktif, bulatkan total ke ratusan terdekat. Harga sudah termasuk PPN. |
| Pembayaran | Selisih positif uang diterima − total adalah kembalian. Jika negatif, tampilkan besar kekurangan dan cegah penyimpanan. |

### Contoh hitung

Empat unit × Rp3.000 menghasilkan bruto Rp12.000. Diskon Rp250 per unit mengurangi Rp1.000. Potongan transaksi Rp500 mengubah subtotal Rp11.000 menjadi Rp10.500. Persentase gabungan 12,5% memerlukan persetujuan untuk Kasir. Uang Rp20.000 menghasilkan kembalian Rp9.500.

> Pembulatan memakai Math.round. Rp10.049 menjadi Rp10.000 dan Rp10.050 menjadi Rp10.100. Potongan dicatat terpisah dari selisih pembulatan.

<!-- halaman -->

## 04 · Stok, nomor dan laporan

| Aturan | Ketentuan |
| --- | --- |
| Stok | Habis bila nol. Menipis bila positif dan tidak melebihi minStock. Aman bila di atas minStock. Periksa kembali harga dan saldo saat menyimpan. |
| Mutasi | Tambah = awal + jumlah. Kurangi = awal − jumlah. Koreksi = jumlah hasil hitung. Selisih = akhir − awal. Penjualan mengurangi stok. Void mengembalikan kuantitas asli. |
| Nomor | TRX-YYYYMMDD-NNNN mengambil tanggal lokal dan urutan tertinggi hari itu ditambah satu, minimal empat digit. Contoh TRX-20261218-0001. |
| Periode | Tanggal awal dan akhir inklusif. Tujuh hari terakhir mencakup hari ini dan enam hari sebelumnya. Hari transaksi mengikuti perangkat. |
| Alokasi | Pendapatan baris = subtotal neto baris × total akhir ÷ jumlah subtotal neto semua baris. Jika pembagi nol, gunakan nol. Filter kategori hanya mengambil baris yang sesuai. |
| Ringkasan | Jumlahkan pendapatan dan unit pada baris terpilih. Hitung transaksi yang memiliki baris terpilih. Rata-rata = omzet ÷ jumlah transaksi, dibulatkan. Tanpa transaksi, rata-rata nol. |

### Mengapa estimasi laba dapat berbeda

Dashboard memakai subtotal item dikurangi biaya barang. Laporan memakai pendapatan sesudah alokasi nilai akhir dikurangi biaya. Jika subtotal Rp12.000, biaya Rp8.000 dan diskon transaksi Rp1.000, laba Dashboard Rp4.000 dan laba Laporan Rp3.000.

Jika biaya historis tidak ada, laporan mencoba harga beli katalog. Baris tanpa biaya yang dapat ditemukan ditandai dan tidak menyumbang estimasi laba. Nilai nol yang sudah tersimpan dianggap biaya nol.

<!-- halaman -->

## 05 · Gambar 1 · Use case dan aktor

Mengikuti [UML Practical Guide](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/uml-practical-guide/) dan [notasi use case](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-use-case-diagram/) dari Visual Paradigm. Aktor berada di luar batas sistem. Setiap oval merujuk pada nomor UC di bab 03.

![Use case dan aktor](diagrams/use-case.svg)

> Segitiga kosong menunjuk ke peran umum. Admin mewarisi fungsi Kasir, dapat melihat semua transaksi dan memberikan persetujuan diskon pada UC-08. Kasir hanya melihat riwayat miliknya.

<!-- halaman -->

## 05 · Gambar 2 · Aktivitas masuk dan sesi

UC-01  /  FR-01  /  TC-01, TC-02, TC-13. Pada kelima [diagram aktivitas](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-activity-diagram/), titik hitam menandai awal dan lingkaran ganda menandai akhir. Belah ketupat memisahkan atau menyatukan alur. Kondisi dalam kurung siku menentukan jalur yang diambil.

![Aktivitas masuk dan sesi](diagrams/activity-login.svg)

> Pembatasan percobaan memakai identitas yang dirapikan dan diubah menjadi huruf kecil. Proteksi ini berlaku di penyimpanan browser yang sama.

<!-- halaman -->

## 05 · Gambar 3 · Aktivitas penjualan

UC-07–11  /  FR-04–06, FR-14–16  /  TC-04–08, TC-12, TC-20–24, TC-36–39.

![Aktivitas penjualan](diagrams/activity-transaksi.svg)

> Batal sebelum penyimpanan hanya membersihkan belanja. Setelah transaksi selesai, Admin harus menggunakan void agar riwayat dan pemulihan stok tetap tercatat.

<!-- halaman -->

## 05 · Gambar 4 · Aktivitas penyesuaian stok

UC-05–06  /  FR-03, FR-10, FR-13  /  TC-19, TC-31–32.

![Aktivitas penyesuaian stok](diagrams/activity-stok.svg)

> Untuk saldo awal 7 dan hasil hitung fisik 5, koreksi mencatat −2. Nilai 5 merupakan saldo akhir. Perubahan melalui form Produk memiliki jalur penyimpanan berbeda.

<!-- halaman -->

## 05 · Gambar 5 · Aktivitas laporan dan ekspor

UC-14–15  /  FR-08, FR-18  /  TC-10, TC-26–27, TC-41.

![Aktivitas laporan dan ekspor](diagrams/activity-laporan.svg)

> Ketika filter kategori aktif, pendapatan berasal dari bagian transaksi yang cocok. Suatu transaksi dapat muncul pada dua laporan kategori tanpa menggandakan nilai penjualan yang dialokasikan.

<!-- halaman -->

## 05 · Gambar 6 · Urutan penyimpanan transaksi

UC-10  /  FR-06  /  TC-08, TC-12, TC-24. Pada [diagram urutan](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-sequence-diagram/), garis vertikal putus-putus menunjukkan lifeline dan balok tipis menandai eksekusi. Panah penuh menunjukkan panggilan, sedangkan garis putus-putus menunjukkan balasan.

![Urutan penyimpanan transaksi](diagrams/sequence-transaksi.svg)

> Fragmen break menghentikan interaksi saat validasi gagal. Loop menulis produk, mutasi lalu transaksi. Alt memisahkan keberhasilan dari upaya pemulihan tiga kunci jika penulisan gagal.

<!-- halaman -->

## 05 · Gambar 7 · Aktivitas void dan pemulihan

UC-13  /  FR-17  /  TC-11, TC-40. Jalur ini berlaku untuk pembatalan seluruh transaksi.

![Aktivitas void dan pemulihan](diagrams/activity-void.svg)

> Simpan status, alasan, waktu dan nama pelaku. Jika proses terputus, cocokkan ulang produk, mutasi dan transaksi. Kode void menulis berurutan tanpa pemulihan tiga kunci seperti commitSale.

<!-- halaman -->

## 05 · Gambar 8 · Model kelas domain

[Diagram kelas](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-class-diagram/) ini memodelkan tanggung jawab domain. Tiga kompartemen memuat nama, atribut dan operasi. Tanda − berarti privat dan + berarti publik. Operasi memetakan fungsi layanan atau store React secara konseptual.

![Model kelas domain](diagrams/class-diagram.svg)

> Belah ketupat hitam menandai komposisi. Satu transaksi memiliki satu atau lebih item. Angka 0..* berarti nol atau lebih, sedangkan 0..1 berarti paling banyak satu. Panah putus-putus menunjukkan ketergantungan.

<!-- halaman -->

## 05 · Gambar 9 · ERD logis Brahamart

Model data ini mengikuti [panduan ERD Visual Paradigm](https://www.visual-paradigm.com/guide/data-modeling/what-is-entity-relationship-diagram/). Dalam notasi crow’s foot, lingkaran berarti nol, garis berarti satu dan cabang tiga berarti banyak. ItemTransaksi disimpan di dalam array items.

![ERD logis Brahamart](diagrams/erd.svg)

> PK adalah pengenal utama dan FK adalah referensi logis. localStorage tidak menegakkan kunci asing. Pengaturan disimpan sebagai satu objek terpisah. Diagram ini menggambarkan relasi data, bukan tabel fisik.

<!-- halaman -->

## 06 · Arsitektur dan persistensi

### Jalur eksekusi

GitHub Actions membangun aplikasi dengan Node 22, npm ci dan Vite. GitHub Pages menyajikan berkas statis. Browser memuat React, memeriksa sesi, lalu menghubungkan halaman ke layanan data.

| Lapisan | Tanggung jawab |
| --- | --- |
| [App.jsx](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/App.jsx) | Rute, izin peran, pemulihan sesi dan pemeriksaan masa diam. |
| [pages](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/pages) dan [components](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/components) | Halaman, tabel, dialog, validasi React Hook Form dan Zod, notifikasi serta fokus. Tailwind CSS mengatur presentasi. |
| [stores](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/stores/index.js) | Zustand menyimpan sesi aktif, keranjang, diskon dan perhitungan sementara. Muat ulang tidak menjamin keranjang bertahan. |
| [api.js](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/lib/api.js) | TanStack Query menangani pembacaan dan mutasi. Pemilihan adapter mengikuti konfigurasi build. |
| [api-local.js](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/lib/api-local.js) | Aturan domain, pemulihan saat penjualan gagal, aktivitas dan penghitungan laporan. |
| [storage.js](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/lib/storage.js) | Pembacaan dan penulisan JSON pada localStorage, data awal dan pemrosesan password. |
| [format.js](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/tree/84de95114df61802afc5b4adbe5a9c3828d09d97/versi-lanjutan/src/lib/format.js) | Format rupiah, tanggal, CSV dan unduhan. Recharts menampilkan grafik. jsPDF membentuk PDF laporan. |

### Batas lingkungan

Data terikat pada origin dan profil browser. Aplikasi React dan /murni/ berada pada origin yang sama serta memakai sejumlah nama kunci yang sama. Gunakan profil browser terpisah untuk membandingkan keduanya. Hindari pengujian destruktif di profil berisi data riil.

Mode Supabase membutuhkan konfigurasi dan pengujian sendiri. RLS, sinkronisasi perangkat dan transaksi database tidak termasuk jaminan deployment yang diperiksa.

<!-- halaman -->

## 06 · Kamus data lokal

Semua nama kunci di bawah memakai awalan kasir_. Jenis ID dapat berbeda antara data awal dan rekaman baru. Aplikasi memakai referensi logis.

| Kunci | Isi dan aturan |
| --- | --- |
| users | id, staffCode, nama, username, email atau telepon, role, isActive, passwordHash, foto dan waktu login. Username dan kontak diperiksa terhadap akun lain. |
| session | userId, nama, role, staffCode, lastActivityAt dan expiresAt. Keluar menghapus sesi. |
| login_attempts | Peta identitas ke count dan lockedUntil. Login berhasil membersihkan catatan identitas terkait. |
| products | id, code, barcode bila tersedia, name, categoryId, unit, purchasePrice, salePrice, stock, minStock dan isActive. Satuan tersedia berupa pcs, pack, dus, pouch dan botol. |
| categories | id dan name. Nama unik. Kategori yang masih dipakai produk tidak boleh dihapus. |
| transactions | id, createdAt, cashierId, cashierName, paymentMethod, itemCount, items, grossSubtotal, subtotal, itemDiscount, discount, totalDiscount, total, received, change dan status. |
| items di transaksi | productId, nama, satuan, harga jual, harga beli, kategori, jumlah, diskon dan subtotal. Data diskon dapat berisi jenis, nilai dan nama penyetuju. Void menambah voidReason, voidedAt dan voidedByName pada transaksi. |
| stock_movements | id, productId, type, quantity, stockBefore, stockAfter, reason, userId, userName dan createdAt. Koreksi manual menyertakan jenis penyesuaian dan catatan. |
| settings | Identitas toko, footer, ukuran struk, PPN, pembulatan, batas stok dan pilihan pembayaran. |
| activity | Catatan internal tindakan, subjek, pelaku dan waktu. Penyimpanan mempertahankan hingga 500 catatan terbaru. Tidak tersedia halaman log khusus. |

<!-- halaman -->

## 06 · Antarmuka dan kondisi batas

### Operasi keyboard

| Tombol | Konteks dan hasil |
| --- | --- |
| F1 / F4 | Fokus ke pencarian produk atau buka diskon transaksi. |
| F8 / F9 | Fokus ke nominal tunai atau minta konfirmasi pembatalan keranjang. |
| Enter | Pada pencarian, kirim kode. Di luar kontrol input, buka pembayaran bila berisi barang. Pada konfirmasi, jalankan pembayaran yang sah atau aksi tombol terfokus. |
| Esc / F2 | Esc menutup dialog yang dapat ditutup atau daftar hasil. F2 berlaku pada diskon dan struk sukses. |
| F10 / Tab | F10 mencetak saat struk sukses terbuka. Tab dan Shift+Tab menelusuri kontrol dialog. |

### Ketentuan visual

Warna indigo menandai aksi utama, hijau menunjukkan hasil positif, kuning menandai uang kurang dan merah disertai teks menjelaskan kesalahan. Gunakan Inter untuk isi dan Poppins untuk judul. Nominal rata kanan dan label status harus dapat dibaca tanpa mengandalkan warna.

### Hal yang perlu diperiksa saat demonstrasi

| Area | Batas implementasi yang diketahui |
| --- | --- |
| Barcode | Form Produk tidak menyediakan input barcode. Validator lokal juga membandingkan barcode kosong. Produk kedua tanpa barcode dapat dianggap duplikat walau kodenya berbeda. |
| Pengaturan | Default stok toko disimpan, tetapi form tambah memakai nilai awal 10. Metode awal terminal adalah Tunai meski daftar metode diambil dari pengaturan. Periksa konfigurasi tanpa Tunai. |
| Konsistensi | Penyesuaian dan void menulis beberapa kunci berurutan. Penjualan mencoba pemulihan jika gagal. Tidak ada penguncian lintas tab. |
| Cetak | Lebar kertas dan hasil cetak fisik dipengaruhi driver dan dialog browser. Cetak ulang memakai detail Riwayat. |

<!-- halaman -->

## 07 · Akses dan pembayaran

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-01**  FR-01 | Coba sandi salah lalu akun Admin dan Kasir aktif. Coba akun nonaktif. | Salah dan nonaktif ditolak. Admin menuju Dashboard, Kasir menuju Kasir. | [L2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2) [L4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-74) |
| **TC-02**  FR-01 | Sebagai Kasir, akses rute Laporan, Pengguna, Pengaturan. Periksa juga aksi tulis di Produk. | Rute khusus Admin kembali ke Kasir. Produk tetap dapat dibaca tanpa aksi tulis. | [06](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-675) [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) [10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1601) [11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1765) |
| **TC-03**  FR-02 | Admin menambah produk memakai kode yang sudah ada. | Pesan kode terpakai muncul. Jumlah produk tidak berubah. | [P9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4934) |
| **TC-04**  FR-04 | Tambahkan barcode 89912345 empat kali pada data awal. | Satu baris berisi empat unit, harga Rp3.000 dan subtotal Rp12.000. | [03](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=95-2) |
| **TC-05**  FR-05, FR-15 | Beli tiga produk seharga Rp15.500. Bayar tunai Rp20.000. | Konfirmasi Rp15.500. Struk mencatat kembalian Rp4.500. | [04](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-2) [05](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-239) |
| **TC-06**  FR-05, FR-15 | Untuk tagihan Rp32.000, masukkan Rp20.000 lalu buka konfirmasi. | Kurang Rp12.000, simpan nonaktif. Kembali menutup dialog tanpa penjualan. | [K7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-1233) |
| **TC-07**  FR-04 | Naikkan kuantitas Aqua melewati stok delapan. | Jumlah berhenti di delapan. Pemindaian tambahan ditolak bila persediaan tidak cukup. | [K11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3856) |

Jalankan TC-07 sebelum TC-08 bila memakai data yang sama. TC-05 dan TC-08 dapat memakai satu penjualan. Uji pemulihan memakai profil sementara.

<!-- halaman -->

## 07 · Pencatatan dan sesi

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-08**  FR-06 | Simpan satu Aqua, satu roti dan satu Chitato. | Satu transaksi terbentuk. Saldo 8, 15 dan 24 menjadi 7, 14 dan 23. Periksa tiga mutasi penjualan. | [05](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-239) [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) |
| **TC-09**  FR-07 | Cari nomor dari TC-05, pilih tanggal yang sesuai dan buka Detail. | Nomor, waktu, barang, kasir dan nilai sesuai struk. Tanggal lain menyaring hasil. | [R1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4351) |
| **TC-10**  FR-08 | Buka periode berisi penjualan TC-05 sebelum dan setelah void. | Omzet awal Rp15.500. Setelah pembatalan, nilai tersebut keluar dari rekap. | [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) [A2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2626) |
| **TC-11**  FR-17 | Admin membuka Detail, mengisi alasan dan mengonfirmasi void. | Status dibatalkan, alasan tersimpan, saldo pulih ke 8, 15 dan 24. | [R2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4538) [R9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1296) [R10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1466) [R11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1617) |
| **TC-12**  FR-06 | Pada profil uji, simulasikan sekali kegagalan penulisan transaksi. | Pesan gagal muncul. Nilai produk, mutasi dan transaksi kembali ke kondisi awal. | [K9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3617) |
| **TC-13**  FR-01 | Kirim form kosong, gagal lima kali, tunggu lima menit. Uji keluar dan diam selama 30 menit. | Kolom wajib ditandai, identitas terkunci sementara, lalu dapat dicoba lagi. Sesi usang kembali ke Login. | [L1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-2) [L3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-38) |
| **TC-14**  FR-12 | Bandingkan Dashboard hari ini dengan transaksi selesai, termasuk penjualan berdiskon. | Omzet, jumlah transaksi dan unit cocok. Grafik memuat tujuh hari dan estimasi laba mengikuti rumus Dashboard. | [02](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-506) |

Kolom Figma membuka contoh visual. Skenario yang bergantung pada data, printer atau waktu tetap perlu diperiksa pada website.

<!-- halaman -->

## 07 · Katalog dan keranjang

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-15**  FR-02 | Tambah satu produk berkode baru, edit harga, nonaktifkan dan aktifkan kembali. | Daftar mencerminkan setiap operasi. Produk nonaktif tidak ditawarkan di Kasir. Uji dua kode baru tanpa barcode secara berurutan. | [P1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2) [P3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-786) [P6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-1900) [P7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3056) [P10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-5289) [P11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-5644) [P13](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-1499) [P14](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-1890) [P16](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2522) |
| **TC-16**  FR-02 | Hapus produk bebas riwayat, lalu coba produk yang pernah terjual. | Yang pertama hilang. Yang kedua tetap ada dan hanya boleh dinonaktifkan. | [P4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-1177) [P5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-1545) [P12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-5999) [P17](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-2) [P18](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-376) |
| **TC-17**  FR-02 | Simpan produk tanpa kode atau nama. Coba angka negatif, lalu cari nama yang tidak ada. | Tidak ada simpan tidak valid. Tampilkan hasil kosong. Uji pula perubahan produk yang sudah hilang. | [P2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-393) [P8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2268) [P15](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-1132) |
| **TC-18**  FR-02 | Tambah kategori, ubah nama, ulangi nama dan hapus kategori terpakai serta kategori bebas. | Nama unik tersimpan. Duplikat dan kategori terpakai ditolak. Kategori bebas terhapus. | [C1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2387) [C2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2780) [C3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-110) [C4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-509) [C5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-908) [C6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-1311) [C7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-1657) |
| **TC-19**  FR-03, FR-13 | Uji saldo 0, 5, 6 dengan minimum 5. Filter status dan cari kode fiktif. | Habis, menipis, aman. Hasil kosong dapat dipulihkan dengan menghapus filter. | [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) [S5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6732) |
| **TC-20**  FR-04 | Cari produk fiktif, pilih barang habis, hapus baris terakhir dan coba diskon. | Sistem memberi keterangan sesuai kondisi. Keranjang kosong tidak dapat dibayar. | [K0](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6150) [K1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6329) [K12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4073) [K14](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4507) |
| **TC-21**  FR-04 | Isi keranjang, tekan F9 dan Esc. Ulangi F9 lalu konfirmasi. | Esc mempertahankan isi. Konfirmasi membersihkan belanja tanpa mengurangi stok. | [K2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-38) |

Kolom Figma membuka contoh visual. Skenario yang bergantung pada data, printer atau waktu tetap perlu diperiksa pada website.

<!-- halaman -->

## 07 · Diskon dan rekap

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-22**  FR-05, FR-14 | Empat unit Rp3.000, diskon item Rp250 per unit, lalu transaksi Rp500. | Potongan item Rp1.000. Subtotal neto Rp11.000. Tagihan Rp10.500. Kasir perlu persetujuan saat diskon gabungan melewati 10%. | [K3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-266) [K5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-749) [K10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2068) [D1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2) |
| **TC-23**  FR-05 | Aktifkan pembulatan. Bandingkan nilai Rp10.049 dan Rp10.050. | Tagihan Rp10.000 dan Rp10.100. PPN tidak ditambahkan lagi. | [11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1765) [04](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-2) |
| **TC-24**  FR-06 | Setelah memilih barang, ubah harga, stok atau status dari tab uji kedua lalu simpan. | Tolak harga berubah, stok kurang atau barang tidak tersedia. Tidak ada catatan penjualan baru. | [K11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3856) [K13](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4290) [K16](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-742) |
| **TC-25**  FR-07 | Buat transaksi oleh dua akun. Saring berdasarkan kasir, status dan metode lalu Reset. | Admin dapat meninjau keduanya. Kasir hanya miliknya. Hasil kosong memberi petunjuk. | [08](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1279) [R4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4875) |
| **TC-26**  FR-08 | Balik tanggal awal dan akhir, lalu pilih periode tanpa transaksi. | Rentang terbalik memblokir ekspor. Rentang kosong tidak menambah omzet. | [A1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6868) [A2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2626) |
| **TC-27**  FR-08 | Gunakan dua kategori dengan subtotal neto Rp6.000 dan Rp4.000 serta total akhir Rp9.000. | Pendapatan teralokasi Rp5.400 dan Rp3.600. Tiap filter menghitung satu transaksi relevan. | [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) |
| **TC-28**  FR-09 | Buat akun baru, ubah data, nonaktifkan lalu aktifkan. Coba sandi pendek, kontak ganda dan username berspasi. | Validasi menolak data salah. Kode staf tersedia saat sukses. Status mengatur login berikutnya. | [U1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4988) [U2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5189) [U3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5393) [U6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5967) [U7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3429) [U9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7027) [U12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-1292) [U15](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2182) [U16](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2352) [U17](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-708) [U18](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-915) |

Kolom Figma membuka contoh visual. Skenario yang bergantung pada data, printer atau waktu tetap perlu diperiksa pada website.

<!-- halaman -->

## 07 · Akun dan persediaan

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-29**  FR-09 | Coba menonaktifkan diri, menurunkan peran Admin aktif terakhir dan mengubah akun hilang. | Kontrol diri dibatasi. Admin terakhir dipertahankan. Akun hilang memberi pesan. | [U10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7197) [U11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7367) [U13](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-1487) |
| **TC-30**  FR-09 | Reset sandi staf dengan nilai pendek, konfirmasi berbeda lalu nilai valid. | Tidak ada perubahan pada kegagalan. Password baru berlaku sesudah simpan. | [U4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5594) [U5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5780) [U8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-1710) [U14](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2012) [U19](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1104) |
| **TC-31**  FR-10 | Dari saldo 0 tambah 10, kurangi 3, koreksi menjadi 5. Coba tanpa alasan. | Urutan 0 → 10 → 7 → 5. Selisih +10, −3, −2. Alasan kosong tidak menghasilkan mutasi. | [S1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-3173) [S2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-3466) [S4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4058) [S6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2793) |
| **TC-32**  FR-10 | Kurangi melebihi stok, tambah nol, simpan saat saldo berubah atau produk hilang. | Tolak setiap perubahan. Tinjau ulang stok terkini sebelum melanjutkan. | [S3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-3759) [S7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-6354) [S8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-6615) [S9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-993) |
| **TC-33**  FR-11 | Ubah nama, footer, lebar struk dan opsi toko. Simpan lalu muat ulang. | Konfigurasi tersimpan. Buka transaksi baru untuk memeriksa efek pada struk dan pembayaran. | [T3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7537) |
| **TC-34**  FR-11 | Kosongkan nama atau semua metode, lalu coba PPN 110%. | Form menolak penyimpanan. Pesan dapat berasal dari browser untuk batas angka. | [T1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6977) [T2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-1914) [T4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-838) |
| **TC-35**  FR-12, FR-13 | Buat lebih dari lima produk menipis dan satu produk nonaktif dengan stok nol. | Dashboard hanya menyajikan maksimal lima produk aktif yang memenuhi ambang. | [02](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-506) [07](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1024) |

Kolom Figma membuka contoh visual. Skenario yang bergantung pada data, printer atau waktu tetap perlu diperiksa pada website.

<!-- halaman -->

## 07 · Konfigurasi dan struk

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-36**  FR-14 | Sebagai Kasir, coba tepat 10%, lalu 20% pada barang Rp500. Beri kredensial kosong, salah dan Admin aktif. | Tepat 10% tidak memicu persetujuan. Pada 20%, pratinjau Rp400. Persetujuan wajib valid sebelum potongan diterapkan. | [D1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2) [D2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-231) [D3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-461) |
| **TC-37**  FR-14 | Isi 110%, nominal per unit melebihi harga atau diskon transaksi melebihi subtotal. | Validasi memblokir potongan tidak sah. Perbaiki nilai atau hapus diskon. | [K4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-507) [K6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-991) [K15](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4692) |
| **TC-38**  FR-15 | Pilih QRIS lalu Debit/Transfer pada transaksi terpisah. Periksa layar konfirmasi dan riwayat. | Tanpa tombol nominal tunai. Diterima sama dengan total, kembali nol. Cocokkan metode. Uji ulang setelah menonaktifkan Tunai. | [K8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6510) [08](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1279) |
| **TC-39**  FR-16 | Pilih 58 dan 80 mm. Cetak, batalkan di browser, lalu cetak ulang dari Riwayat. | Pratinjau menggunakan area cetak. Tidak ada mutasi atau transaksi kedua. Verifikasi ukuran pada printer sasaran. | [05](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-239) [R1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4351) |
| **TC-40**  FR-17 | Void tanpa alasan, lalu dengan alasan. Ulangi untuk transaksi batal dan uji nomor yang hilang. | Tidak ada pengembalian stok ganda. Alasan wajib. Riwayat menyimpan status dan pelaku pembatalan. | [R3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4706) [R5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2285) [R6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2436) [R7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-6876) [R8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-981) |
| **TC-41**  FR-18 | Unduh CSV dan PDF pada filter yang sama. Bandingkan periode, ringkasan dan produk. | Berkas dapat dibuka. Nilai sama dengan laporan untuk filter tersebut. | [09](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1424) |
| **TC-42**  FR-19 | Ubah nama dan kontak sendiri. Uji kosong, format salah serta kontak akun lain. | Hanya nilai valid dan unik tersimpan. Username dan kode staf tetap. | [F1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-7130) [F2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7696) [F5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-8136) [F7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-691) |

Kolom Figma membuka contoh visual. Skenario yang bergantung pada data, printer atau waktu tetap perlu diperiksa pada website.

<!-- halaman -->

## 07 · Pemulihan dan profil

Gunakan profil uji terpisah. Kecuali dinyatakan lain, mulai dengan data contoh dan sesi aktif sesuai peran. Kolom hasil adalah kriteria penerimaan.

| Uji dan FR | Langkah dan data | Hasil yang diharapkan | Figma |
| --- | --- | --- | --- |
| **TC-43**  FR-19 | Unggah JPG valid, hapus, coba format lain, lebih dari 2 MB, berkas rusak dan kegagalan pemrosesan. | Foto yang valid diproses. Kegagalan ditampilkan dan tidak mengganti data tersimpan. | [F3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7844) [F8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2) [F9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-150) [F10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-298) [F11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-446) [F12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-594) |
| **TC-44**  FR-19 | Uji sandi lama salah, sandi baru sama, pendek, konfirmasi berbeda dan pasangan sah. | Form menolak kasus salah. Setelah sukses, login berikutnya menerima sandi baru. | [F4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7992) [F6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-8284) [F7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-691) |
| **TC-45**  FR-20 | Unduh JSON dan CSV produk. Periksa nama kelompok dan kolom tanpa membagikan berkas. | JSON memuat lima kelompok. CSV memuat delapan kolom produk. Tidak ada perubahan saldo. | [11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-1765) |
| **TC-46**  FR-21 | Simulasikan permintaan awal gagal untuk delapan halaman yang memakai status data. Pulihkan dan tekan Coba lagi. | Tampil pesan spesifik halaman. Percobaan ulang memuat data tanpa transaksi tambahan. | [E1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2268) [E2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2357) [E3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2446) [E4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2535) [E5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2624) [E6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2704) [E7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2793) [E8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2882) |
| **TC-47**  FR-21 | Gunakan Tab dan Shift+Tab dalam dialog. Tekan Enter pada Kembali lalu periksa Esc dan pesan setelah gagal simpan. | Fokus tetap dalam dialog selama terbuka. Kembali dan Esc tidak menjual barang. Pesan gagal tetap terbaca saat dialog terbuka. | [04](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=96-2) [K2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-38) [K7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-1233) [K9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3617) |

Kolom Figma membuka contoh visual. Skenario yang bergantung pada data, printer atau waktu tetap perlu diperiksa pada website.

<!-- halaman -->

## 07 · Kriteria mutu dan verifikasi

Target yang memerlukan metrik atau perangkat tambahan dipisahkan dari observasi build lokal.

| ID | Kriteria dan cara memeriksa | Status bukti |
| --- | --- | --- |
| NFR-01 | Kasir baru menyelesaikan penjualan setelah pelatihan paling lama 15 menit. Periksa teks isi 14 px, fokus, status dan pesan kesalahan. | Sampel Dashboard dan keyboard. Uji pengguna belum dilakukan. |
| NFR-02 | Target pencarian <1 detik, tambah item <0,5 detik, simpan <2 detik dan muat awal <3 detik. Ulangi dengan 5.000 produk dan catat perangkat serta persentil ke-95. | Belum diukur. Filter daftar ada di klien. |
| NFR-03 | Uji pembatasan rute, lima kegagalan, kedaluwarsa dan HTTPS. Hash lokal SHA-256 tanpa salt dan kontrol UI hanya sesuai lingkup demo. | Login dan rute diuji sebagian. Tanpa jaminan isolasi server. |
| NFR-04 | Cocokkan transaksi, item, mutasi dan saldo. Uji kegagalan penulisan serta void berulang. | TC-08, TC-11 dan TC-12 untuk satu profil. |
| NFR-05 | Kesalahan dapat dipulihkan. Cadangan dapat dibuka dan diperiksa. | TC-45–47 perlu uji lengkap. |
| NFR-06 | Pisahkan halaman, store dan adapter. Jalankan build dan regresi setelah perubahan. | Struktur sumber dan build tersedia. |
| NFR-07 | Periksa dua versi terkini Chrome, Edge, Firefox dan Safari, mulai 1024 × 600, dengan keyboard dan cetak. | Chrome desktop diuji. Matriks lintas browser belum lengkap. |
| NFR-08 | Jalankan lokal dengan Vite dan terbitkan build statis melalui GitHub Pages. | URL dan bundle terverifikasi. |
| NFR-09 | Bahasa Indonesia, rupiah tanpa desimal, format id-ID. Atur perangkat ke Asia/Jakarta untuk pengujian WIB. | Batas hari mengikuti waktu lokal. |
| NFR-10 | Pisahkan layanan data untuk memudahkan pergantian adapter. Uji ulang sebelum memperluas ke banyak perangkat. | Adapter tersedia. Multi-cabang di luar cakupan. |

<!-- halaman -->

## 08 · Hasil regresi dan batas bukti

**25 dari 25 hasil skrip lulus** pada 18 Desember 2026. Pengujian memakai Chrome headless, profil sementara, data awal lokal dan build React yang sama dengan deployment. Ini bukan pernyataan bahwa setiap langkah dari 47 TC sudah diuji.

| Pemeriksaan | Hasil | Observasi yang tercatat |
| --- | --- | --- |
| Login dan pembatasan | 6 / 6 | Kredensial keliru, akun nonaktif, masuk dua peran, pengalihan tiga rute khusus Admin dan login ulang Admin. |
| Katalog dan keranjang | 3 / 3 | Kode duplikat tidak menaikkan jumlah produk. Empat unit Rp3.000 menjadi Rp12.000. Kuantitas Aqua dibatasi delapan. |
| Pembayaran dan pemulihan | 3 / 3 | Kekurangan Rp12.000 tidak disimpan. Rp15.500 dibayar Rp20.000 menghasilkan Rp4.500. TC-08 diperiksa di dalam TC-05. TC-12 memulihkan tiga kunci. |
| Persetujuan diskon | 2 / 2 | Kasir memerlukan Admin pada diskon 20%. Nilai Rp500 menjadi Rp400 dan dialog tertutup sesudah persetujuan. |
| Riwayat, laporan dan void | 6 / 6 | Detail ditemukan, nilai tampil sebelum void, CSV terbentuk, saldo 7/14/23 pulih ke 8/15/24, omzet dikeluarkan dan area cetak ulang tersedia. |
| Akun, stok dan pengaturan | 4 / 4 | Cegah penonaktifan diri, tolak alasan kosong lalu tambah 5 unit, cek persistensi pengaturan dan keberadaan form profil. |
| Tampilan Dashboard | 1 / 1 | Skrip tidak menemukan elemen di bawah 13,5 px pada sampel. Pemeriksaan keberadaan SVG tidak membuktikan akurasi grafik. |

### Cara mengulang

Bangun versi-lanjutan dengan npm ci dan npm run build. Sajikan dist di 127.0.0.1 port 8125. Dari tools/uji jalankan python gen-lanjutan.py, kemudian node cdp.mjs lanjutan-a.json dan bagian b secara berurutan dalam profil Chrome sementara yang sama pada port 9333. Jangan gunakan profil kerja karena data uji diinisialisasi ulang.

> Regresi awal FR-14 masih membawa keranjang TC-12. Skrip diperbaiki untuk menutup dialog pembayaran dan mengonfirmasi F9 sebelum menguji ulang. Kriteria Rp400 tetap sama.

<!-- halaman -->

## 08 · Acuan pemeriksaan dosen

### Website dan repositori

[GitHub Pages · aplikasi React](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/)  /  [Repositori](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana)  /  [Commit 84de951](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/commit/84de95114df61802afc5b4adbe5a9c3828d09d97)  /  [Workflow sukses](https://github.com/FarrellJoe/project_sistem_kasir_minimarket_sederhana/actions/runs/50205270646)

Alamat yang diverifikasi pada 18 Desember 2026 adalah https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/ Halaman dan assets/index-BpZ4bNvu.js merespons HTTP 200. Bundle memuat label Kurang bayar. Bukti tersebut memverifikasi penerbitan, sedangkan regresi fungsional dijalankan pada build lokal.

### Figma dan jalur demonstrasi

[Daftar isi desain](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=100-2)  /  [Jalankan prototipe](https://www.figma.com/proto/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=100-2&starting-point-node-id=100-2)

| Modul | Contoh urutan pemeriksaan |
| --- | --- |
| Penjualan | 01 → 02 → 03 → 04 → 05. Bandingkan K7 ketika uang kurang dan D1 ketika perlu Admin. |
| Produk | 06 → P1 → P2 → P13 → P14. Bandingkan P4 → P5 dengan P17 → P18. |
| Void | 08 → R1 → R2 → R3 → R9 → R10 → R11. Cocokkan stok dan laporan. |
| Pengguna | 10 → U1 → U2 → U17 → U18. Reset memakai U4 → U5 → U19 → U14. |

Frame Figma adalah contoh keadaan terpisah. Nilai dan akun dapat berbeda antarskenario. Bilah simulasi dan tombol Berikutnya adalah alat bantu navigasi desain. Input, perubahan stok, berkas dan sesi harus diverifikasi dalam aplikasi.

### Rujukan visual

[Panduan merek](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=81-3)  /  [Panduan visual](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=83-54). Ekspor mockup lama tidak digunakan sebagai acuan penerimaan. Lampiran berikutnya memetakan semua 114 skenario ke TC.

<!-- halaman -->

## 09 · M1 · Login dan kasir

[Buka kelompok di Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2971)  /  24 skenario. Klik kode untuk membuka frame yang bersangkutan.

| Frame | Kondisi antarmuka | Uji terkait |
| --- | --- | --- |
| [L1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-2) | Login kosong | TC-13 |
| [L2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2) | Kredensial salah | TC-01 |
| [L3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-38) | Login terkunci | TC-13 |
| [L4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-74) | Akun nonaktif | TC-01 |
| [K0](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6150) | Keranjang kosong | TC-20 |
| [K1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6329) | Produk tidak ditemukan | TC-20 |
| [K2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-38) | Batalkan transaksi | TC-21, TC-47 |
| [K3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-266) | Diskon transaksi | TC-22 |
| [K4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-507) | Diskon melebihi subtotal | TC-37 |
| [K5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-749) | Diskon item | TC-22 |
| [K6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-991) | Persentase tidak valid | TC-37 |
| [K7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=103-1233) | Uang kurang | TC-06, TC-47 |
| [K8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6510) | Pembayaran QRIS | TC-38 |
| [K9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3617) | Penyimpanan gagal | TC-12, TC-47 |
| [K10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2068) | Diskon diterapkan | TC-22 |
| [K11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3856) | Stok tidak cukup | TC-07, TC-24 |
| [K12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4073) | Produk habis | TC-20 |
| [K13](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4290) | Produk sudah tidak tersedia | TC-24 |
| [K14](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4507) | Keranjang belum diisi | TC-20 |
| [K15](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4692) | Diskon per unit terlalu besar | TC-37 |
| [K16](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-742) | Harga produk berubah | TC-24 |
| [D1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2) | Persetujuan diskon | TC-22, TC-36 |
| [D2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-231) | Kredensial admin kosong | TC-36 |
| [D3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-461) | Persetujuan ditolak | TC-36 |

<!-- halaman -->

## 09 · M2 · Produk dan kategori

[Buka kelompok di Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-3099)  /  25 skenario. Klik kode untuk membuka frame yang bersangkutan.

| Frame | Kondisi antarmuka | Uji terkait |
| --- | --- | --- |
| [P1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2) | Tambah produk | TC-15 |
| [P2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-393) | Validasi produk | TC-17 |
| [P3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-786) | Ubah produk | TC-15 |
| [P4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-1177) | Hapus permanen | TC-16 |
| [P5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-1545) | Produk pernah terjual | TC-16 |
| [P6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-1900) | Nonaktifkan produk | TC-15 |
| [P7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3056) | Aktifkan produk | TC-15 |
| [P8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2268) | Produk tidak ditemukan | TC-17 |
| [P9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-4934) | Kode sudah digunakan | TC-03 |
| [P10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-5289) | Produk disimpan | TC-15 |
| [P11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-5644) | Perubahan disimpan | TC-15 |
| [P12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-5999) | Produk dihapus | TC-16 |
| [P13](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-1499) | Form produk terisi | TC-15 |
| [P14](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-1890) | Produk baru di katalog | TC-15 |
| [P15](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-1132) | Produk tidak ditemukan | TC-17 |
| [P16](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2522) | Produk diaktifkan | TC-15 |
| [C1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2387) | Kelola kategori | TC-18 |
| [C2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-2780) | Ubah kategori | TC-18 |
| [C3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-110) | Kategori masih dipakai | TC-18 |
| [C4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-509) | Kategori duplikat | TC-18 |
| [C5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-908) | Kategori ditambahkan | TC-18 |
| [C6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-1311) | Kategori dihapus | TC-18 |
| [C7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-1657) | Kategori tersimpan | TC-18 |
| [P17](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-2) | Hapus produk tanpa riwayat | TC-16 |
| [P18](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-376) | Katalog setelah dihapus | TC-16 |

<!-- halaman -->

## 09 · M3 · Stok dan riwayat

[Buka kelompok di Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-3222)  /  20 skenario. Klik kode untuk membuka frame yang bersangkutan.

| Frame | Kondisi antarmuka | Uji terkait |
| --- | --- | --- |
| [S1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-3173) | Tambah stok | TC-31 |
| [S2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-3466) | Kurangi stok | TC-31 |
| [S3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-3759) | Stok menjadi negatif | TC-32 |
| [S4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4058) | Koreksi stok | TC-31 |
| [S5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6732) | Pencarian kosong | TC-19 |
| [S6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2793) | Stok diperbarui | TC-31 |
| [S7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-6354) | Stok telah berubah | TC-32 |
| [S8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-6615) | Produk tidak ditemukan | TC-32 |
| [S9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-993) | Jumlah penyesuaian nol | TC-32 |
| [R1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4351) | Detail transaksi | TC-09, TC-39 |
| [R2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4538) | Void transaksi | TC-11 |
| [R3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4706) | Alasan wajib diisi | TC-40 |
| [R4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4875) | Pencarian kosong | TC-25 |
| [R5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2285) | Transaksi dibatalkan | TC-40 |
| [R6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2436) | Detail setelah void | TC-40 |
| [R7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-6876) | Transaksi sudah dibatalkan | TC-40 |
| [R8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-981) | Transaksi tidak ditemukan | TC-40 |
| [R9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1296) | Alasan void terisi | TC-11 |
| [R10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1466) | Stok dikembalikan | TC-11 |
| [R11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1617) | Bukti void tanpa diskon | TC-11 |

<!-- halaman -->

## 09 · M4 · Pengguna

[Buka kelompok di Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-3315)  /  19 skenario. Klik kode untuk membuka frame yang bersangkutan.

| Frame | Kondisi antarmuka | Uji terkait |
| --- | --- | --- |
| [U1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-4988) | Tambah pengguna | TC-28 |
| [U2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5189) | Validasi pengguna | TC-28 |
| [U3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5393) | Ubah pengguna | TC-28 |
| [U4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5594) | Reset password | TC-30 |
| [U5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5780) | Password terlalu pendek | TC-30 |
| [U6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-5967) | Nonaktifkan akun | TC-28 |
| [U7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-3429) | Aktifkan akun | TC-28 |
| [U8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-1710) | Konfirmasi tidak cocok | TC-30 |
| [U9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7027) | Username sudah dipakai | TC-28 |
| [U10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7197) | Perlindungan akun sendiri | TC-29 |
| [U11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7367) | Admin terakhir | TC-29 |
| [U12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-1292) | Username dan sandi tidak valid | TC-28 |
| [U13](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-1487) | Akun tidak ditemukan | TC-29 |
| [U14](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2012) | Password direset | TC-30 |
| [U15](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2182) | Pengguna tersimpan | TC-28 |
| [U16](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2352) | Akun diaktifkan | TC-28 |
| [U17](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-708) | Data pengguna terisi | TC-28 |
| [U18](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-915) | Pengguna baru tersimpan | TC-28 |
| [U19](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=110-1104) | Password baru terisi | TC-30 |

<!-- halaman -->

## 09 · M5 · Laporan, pengaturan dan profil

[Buka kelompok di Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-3403)  /  26 skenario. Klik kode untuk membuka frame yang bersangkutan.

| Frame | Kondisi antarmuka | Uji terkait |
| --- | --- | --- |
| [A1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6868) | Tanggal terbalik | TC-26 |
| [A2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-2626) | Periode tanpa transaksi | TC-10, TC-26 |
| [T1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-6977) | Nama toko wajib diisi | TC-34 |
| [T2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-1914) | Metode bayar wajib dipilih | TC-34 |
| [T3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7537) | Pengaturan disimpan | TC-33 |
| [T4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-838) | PPN di luar batas | TC-34 |
| [F1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=104-7130) | Validasi profil dan password | TC-42 |
| [F2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7696) | Kontak sudah digunakan | TC-42 |
| [F3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7844) | Foto terlalu besar | TC-43 |
| [F4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-7992) | Password lama salah | TC-44 |
| [F5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-8136) | Profil disimpan | TC-42 |
| [F6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=105-8284) | Password diganti | TC-44 |
| [F7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-691) | Kontak dan sandi tidak valid | TC-42, TC-44 |
| [F8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-2) | Format foto salah | TC-43 |
| [F9](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-150) | Foto melebihi 2 MB | TC-43 |
| [F10](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-298) | Foto gagal dibaca | TC-43 |
| [F11](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-446) | File foto rusak | TC-43 |
| [F12](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=106-594) | Foto gagal diproses | TC-43 |
| [E1](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2268) | Gagal memuat dashboard | TC-46 |
| [E2](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2357) | Gagal memuat produk | TC-46 |
| [E3](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2446) | Gagal memuat stok | TC-46 |
| [E4](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2535) | Gagal memuat riwayat transaksi | TC-46 |
| [E5](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2624) | Gagal memuat laporan | TC-46 |
| [E6](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2704) | Gagal memuat pengguna | TC-46 |
| [E7](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2793) | Gagal memuat pengaturan | TC-46 |
| [E8](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=107-2882) | Gagal memuat profil | TC-46 |
