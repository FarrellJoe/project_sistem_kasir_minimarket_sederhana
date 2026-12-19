# Perkakas Uji Regresi

Skrip uji regresi yang dipakai untuk matriks bukti di `docs/arsip/AUDIT.md` §5 (18 November 2026).
Driver-nya bebas dependensi: hanya Node.js dan Chrome yang sudah terpasang.

Hasil pengujian SRS tersedia di [regresi.json](../../docs/regresi.json). Jalankan bagian A dan B berurutan pada profil browser uji yang sama. Bagian A membersihkan penyimpanan lokal pada origin pengujian.

## Berkas

| Berkas | Isi |
| --- | --- |
| `cdp.mjs` | Driver Chrome DevTools Protocol. Membaca daftar langkah JSON, menjalankan `goto` / `eval` / `wait` / `shot` / `inject`, lalu mencetak nilai tiap `eval`. |
| `gen-murni.py` | Menghasilkan `murni-steps.json`: 25 asersi untuk `versi-murni/` (TC-01…TC-12 + FR-09/10/11/14/16/18/19 + NFR-01). |
| `gen-lanjutan.py` | Menghasilkan `lanjutan-a.json` dan `lanjutan-b.json`: 25 hasil termasuk satu pemeriksaan login awal Admin untuk `versi-lanjutan/`. Dibagi dua bagian karena satu rangkaian penuh melewati batas waktu satu panggilan. |

Berkas `*-steps.json`, `lanjutan-a.json`, dan `lanjutan-b.json` adalah keluaran generator (lihat `.gitignore`).

## Menjalankan

```bash
# 1. dua server (dari akar repo, masing-masing di terminal sendiri)
cd versi-murni && python -m http.server 8000
cd versi-lanjutan && npm run build && cd dist && python -m http.server 8125

# 2. Chrome headless dengan port debug
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new \
  --remote-debugging-port=9333 --user-data-dir="$USERPROFILE/AppData/Local/Temp/chrome-uji" \
  --no-first-run --disable-gpu --window-size=1440,900 about:blank &

# 3. versi-murni
cd tools/uji && python gen-murni.py && node cdp.mjs murni-steps.json

# 4. versi-lanjutan (dua bagian, berurutan — bagian B memakai data bagian A)
cd tools/uji && python gen-lanjutan.py && node cdp.mjs lanjutan-a.json && node cdp.mjs lanjutan-b.json
```

Baca hasilnya dari baris `EVAL "<label>"` lalu `=> {"tc":..,"pass":true|false,...}`.
Rangkaian ini mengosongkan `localStorage` di awal, jadi data demo lama di profil Chrome uji akan hilang.

## Catatan

- Asersi memeriksa lapisan data (`localStorage`) **dan** tampilan sekaligus; nilai yang dicatat pada `detail` adalah angka nyata (total, kembalian, stok sebelum/sesudah, status transaksi).
- `window.onerror` dan `unhandledrejection` dipasang lewat langkah `inject` di setiap halaman; NFR-01 membaca daftarnya di akhir.
- Jangan menambah jeda `await` panjang di dalam satu `eval`: halaman React memuat chunk secara lazy, dan penantian panjang membuat konteks evaluasi bisa hilang. Pakai pola `waitFor` (sudah ada di `gen-lanjutan.py`).
- Dialog React memakai `role="dialog"` dengan `aria-label` = judul; bila ada dua tombol `type="submit"` di satu dialog, pilih berdasarkan teks tombolnya, bukan `type`.
