# Tinjauan UX terminal kasir Brahamart

18 Desember 2026 · Acuan SRS 1.9 bagian 2.5, NFR-01 dan pintasan bagian 8.4

Fokus evaluasi adalah transaksi penjualan di versi React. Perbandingan dengan versi HTML mencakup pembayaran dan pembatalan. Prioritas tertinggi diberikan pada kesalahan yang bisa mencatat penjualan tanpa sengaja atau menghilangkan isi keranjang.

| Heuristik Nielsen | Temuan dan keputusan desain | Cara memeriksa |
| --- | --- | --- |
| 1. Visibilitas status sistem | Kembalian Rp0 bisa berarti uang pas atau kurang. React kini menunjukkan selisih beserta labelnya. Versi HTML menampilkan kekurangan di ringkasan setelah nominal diisi. | Masukkan Rp10.000, Rp15.000 dan Rp20.000 untuk tagihan Rp15.000. Periksa label dan selisihnya. |
| 2. Kesesuaian dengan dunia nyata | Tombol uang pas masih muncul untuk pembayaran nontunai. React hanya menampilkan pilihan pecahan saat transaksi tunai dan mengingatkan kasir untuk mengecek penerimaan dana nontunai. | Pindah dari Tunai ke QRIS dan kembali. |
| 3. Kendali pengguna | F9 langsung mengosongkan keranjang React. Dialog kini merinci jumlah item, nilai transaksi dan dampak terhadap diskon. | Tekan F9 lalu Esc. Pastikan jumlah, nominal dan diskon tetap sama. Ulangi dan konfirmasi pembatalan. |
| 4. Konsistensi | Tombol Batal dan F9 kini membuka konfirmasi yang sama. Kembali di pembayaran hanya menutup dialog. | Bandingkan hasil lewat mouse dan keyboard. |
| 5. Pencegahan kesalahan | Enter saat fokus di tombol pembatalan bisa menyimpan transaksi. Kedua versi kini menghormati aksi tombol. React juga menonaktifkan simpan saat uang kurang. | Fokuskan tombol kembali saat uang pas. Tekan Enter dan pastikan stok serta riwayat tetap. |
| 6. Pengenalan lebih mudah daripada mengingat | Ringkasan dan konfirmasi React menampilkan label selisih yang sama. Status metode terpilih tersedia untuk pembaca layar. | Periksa metode aktif dan nominal tanpa menutup konfirmasi. |
| 7. Efisiensi | F8 sebelumnya mengarah ke kolom di belakang dialog React. Nominal kini bisa disunting langsung di konfirmasi. | Tekan F8, koreksi nominal lalu Enter. |
| 8. Desain minimalis | Pilihan nominal yang lebih kecil dari total memenuhi ruang tanpa melunasi tagihan. React menyaring pilihan tersebut. | Untuk tagihan Rp60.000, cek bahwa hanya Uang pas dan Rp100.000 ditawarkan. |
| 9. Pemulihan kesalahan | Pesan gagal simpan bisa hilang bersama notifikasi. React kini mempertahankan pesan di dialog pembayaran. | Simulasikan kegagalan penyimpanan pada data uji. Periksa pesan dan isi keranjang. |
| 10. Bantuan | Keterangan F8 kini ada di kolom dialog. Pencarian kosong karena tidak ada kecocokan memberi saran memeriksa nama atau barcode. | Cari kode fiktif lalu tekan Esc dan masukkan kode valid. |

## Halaman pendukung React

Dashboard, Produk, Stok, Riwayat, Laporan, Pengguna, Pengaturan dan Profil kini membedakan proses memuat data awal dari kegagalan pemuatan. Tombol Coba lagi meminta ulang data yang gagal. Ini mengurangi risiko membaca angka nol sebagai hasil penjualan ketika laporan belum tersedia. Saat menguji, putuskan koneksi sebelum membuka halaman pada mode server, lalu pulihkan dan tekan Coba lagi.

## Sebelum menyelaraskan mockup

Uji dengan kasir baru tanpa arahan setelah pelatihan maksimal 15 menit sesuai NFR-01. Amati transaksi pertama, koreksi jumlah, pembatalan yang tidak disengaja dan pembayaran kurang. Catat waktu, kesalahan dan saat kasir meminta bantuan. Ulangi dengan pemindai fisik dan layar sempit.

Gunakan tampilan transaksi, dialog pembayaran dan struk dari build yang sudah disetujui sebagai acuan Figma. Audit halaman admin, pengujian pengguna dan sinkronisasi dokumen masih terpisah dari evaluasi terminal ini.

### Catatan untuk revisi Figma

Ekspor Kasir.png menampilkan F2 di kolom pencarian dan F1 pada legenda. Website memakai F1 untuk mencari dan F8 untuk nominal, sementara mockup lama menyebut F8 untuk menahan transaksi. Sesuaikan legenda, metode pembayaran dan identitas Brahamart dengan aplikasi. Pisahkan contoh peran admin dan kasir agar menu yang muncul sesuai hak akses.

Pada layar desktop, daftar produk cepat kini membungkus nama panjang. Ringkasan pembayaran mengikuti guliran saat daftar belanja memanjang. Pilihan nominal memakai dua kolom. Buat contoh tampilan uang kurang, uang pas, kembalian dan konfirmasi pembatalan selain transaksi sukses.
