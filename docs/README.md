# Dokumentasi Brahamart

**[Baca SRS (PDF)](SRS.pdf)** · [Website](https://farrelljoe.github.io/project_sistem_kasir_minimarket_sederhana/) · [Figma](https://www.figma.com/design/a5UcThzgsCSLuMSkZ0hxHA/Sistem-Kasir-Minimarket-POS?node-id=100-2) · [Kode sumber](../versi-lanjutan/src/)

| Bagian | Isi |
| --- | --- |
| [SRS dalam Markdown](SRS.md) | Sumber dokumen yang dapat dicari di GitHub |
| [Diagram](diagrams/) | Gambar pada halaman 20–28 dalam format SVG |
| [Hasil pengujian](regresi.json) | Bukti regresi untuk dibaca bersama bab 08 dan [petunjuk uji](../tools/uji/) |
| [Identitas visual](brand-guidelines.md) | Logo, tipografi, dan warna |

## Diagram menurut urutan SRS

1. [Use case dan aktor](diagrams/use-case.svg)
2. [Aktivitas masuk dan sesi](diagrams/activity-login.svg)
3. [Aktivitas penjualan](diagrams/activity-transaksi.svg)
4. [Aktivitas penyesuaian stok](diagrams/activity-stok.svg)
5. [Aktivitas laporan dan ekspor](diagrams/activity-laporan.svg)
6. [Urutan penyimpanan transaksi](diagrams/sequence-transaksi.svg)
7. [Aktivitas void dan pemulihan](diagrams/activity-void.svg)
8. [Model kelas domain](diagrams/class-diagram.svg)
9. [ERD logis Brahamart](diagrams/erd.svg)

## Berkas pendukung

Folder [arsip](arsip/) berisi catatan pengembangan dan tangkapan layar terdahulu. Gunakan tautan Figma di atas untuk menilai antarmuka. Folder [superpowers](superpowers/) berisi catatan teknis desain.

Untuk membuat ulang dokumen dari akar repositori, jalankan `node tools/gen_srs_diagrams.mjs`, lalu `python tools/gen_srs_pdf.py` dengan Chrome terpasang. Proses ini menghasilkan HTML untuk pencetakan dan PDF untuk dibaca.
