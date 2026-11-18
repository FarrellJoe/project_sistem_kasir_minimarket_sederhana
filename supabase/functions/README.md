# Edge Functions

Dua fungsi Deno yang memegang `service_role` key — hal yang tidak boleh ada di
bundle web. Semua permintaan wajib datang dari **Admin aktif**; pemeriksaannya
memakai JWT pemanggil (`supabase/functions/_shared/admin.ts`), bukan kunci
service, sehingga RLS tetap berlaku saat memeriksa peran.

| Fungsi | Dipakai halaman | Isi |
| --- | --- | --- |
| `admin-create-user` | Pengguna → Tambah pengguna | `auth.admin.createUser()` + baris `profiles` dengan kode staf berurutan (ADM-0102, KSR-0882, …) |
| `admin-reset-password` | Pengguna → Reset | `auth.admin.updateUserById()` |

Berkas di folder ini adalah TypeScript Deno, bukan bagian dari build Vite.
Galat "Cannot find name 'Deno'" dari language server Node diabaikan — runtime
yang menjalankannya adalah Supabase Edge Runtime.

## Deploy

```bash
supabase login
supabase link --project-ref <ref>

supabase functions deploy admin-create-user
supabase functions deploy admin-reset-password
```

`SUPABASE_URL`, `SUPABASE_ANON_KEY`, dan `SUPABASE_SERVICE_ROLE_KEY` disediakan
otomatis oleh platform; tidak perlu diisi manual.

## Uji cepat setelah deploy

```bash
# tanpa token → 401
curl -i -X POST "$SUPABASE_URL/functions/v1/admin-create-user" -H "Content-Type: application/json" -d '{}'

# dengan token kasir → 403 (hanya Admin aktif)
curl -i -X POST "$SUPABASE_URL/functions/v1/admin-reset-password" \
  -H "Authorization: Bearer <access_token_kasir>" -H "Content-Type: application/json" \
  -d '{"id":"<uuid>","password":"rahasia123"}'
```

## Batasan

Jika Edge Function belum di-deploy, halaman Pengguna menampilkan pesan yang
menyebutkan nama fungsinya alih-alih gagal diam-diam. Perilaku ini diuji lewat
`api-supabase.js` (pesan `edge-function`), bukan lewat uji basis data lokal —
PGlite tidak menjalankan Deno.
