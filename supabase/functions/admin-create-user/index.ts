/* =========================================================
   admin-create-user — tambah akun Admin/Kasir (FR-09)
   ---------------------------------------------------------
   Aplikasi web tidak boleh memegang service_role key, sedangkan
   auth.admin.createUser() memerlukannya. Edge Function ini menjadi satu-
   satunya pintu: memeriksa bahwa pemanggil Admin aktif, membuat akun Auth,
   lalu menulis baris public.profiles dengan kode staf berurutan.

   Permintaan:  POST { nama, username, email, role, password, isActive? }
   Balasan:     { user: { id, staffCode, nama, username, email, role, isActive } }
   ========================================================= */

import { corsHeaders, fail, json, nextStaffCode, requireAdmin, serviceClient } from '../_shared/admin.ts';

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: corsHeaders });
  }
  if (req.method !== 'POST') {
    return fail('Metode tidak didukung.', 'method', 405);
  }

  const denied = await requireAdmin(req);
  if (denied) return denied;

  let payload: Record<string, unknown>;
  try {
    payload = await req.json();
  } catch {
    return fail('Data permintaan tidak terbaca.', 'payload');
  }

  const nama = String(payload.nama ?? '').trim();
  const username = String(payload.username ?? '').trim().toLowerCase();
  const email = String(payload.email ?? '').trim().toLowerCase();
  const password = String(payload.password ?? '');
  const role = payload.role === 'admin' ? 'admin' : 'kasir';
  const isActive = payload.isActive !== false;

  if (!nama) return fail('Nama wajib diisi.', 'nama');
  if (!/^[a-z0-9._-]{3,24}$/.test(username)) {
    return fail('Username 3–24 karakter, hanya huruf kecil, angka, titik, garis bawah, atau strip.', 'username');
  }
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    return fail('Kontak harus berupa email yang valid.', 'email');
  }
  if (password.length < 8) {
    return fail('Password minimal 8 karakter.', 'password');
  }

  const supabase = serviceClient();

  const { data: duplicate } = await supabase
    .from('profiles')
    .select('id')
    .or(`username.eq.${username},email.eq.${email}`)
    .maybeSingle();
  if (duplicate) {
    return fail('Username atau kontak sudah digunakan.', 'duplicate');
  }

  const staffCode = await nextStaffCode(role);

  const { data: created, error: authError } = await supabase.auth.admin.createUser({
    email,
    password,
    email_confirm: true,
    user_metadata: { nama, username, role },
  });
  if (authError || !created?.user) {
    return fail(authError?.message ?? 'Akun gagal dibuat.', 'auth');
  }

  const { data: profile, error: profileError } = await supabase
    .from('profiles')
    .insert({
      id: created.user.id,
      staff_code: staffCode,
      nama,
      username,
      email,
      role,
      is_active: isActive,
    })
    .select()
    .single();

  if (profileError) {
    /* Jangan tinggalkan akun Auth tanpa profil. */
    await supabase.auth.admin.deleteUser(created.user.id);
    return fail(profileError.message, 'profile');
  }

  return json({
    user: {
      id: profile.id,
      staffCode: profile.staff_code,
      nama: profile.nama,
      username: profile.username,
      email: profile.email,
      role: profile.role,
      isActive: profile.is_active,
      lastLoginAt: null,
    },
  });
});
