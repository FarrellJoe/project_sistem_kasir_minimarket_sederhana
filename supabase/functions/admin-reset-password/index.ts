/* =========================================================
   admin-reset-password — reset password pengguna lain (FR-09)
   ---------------------------------------------------------
   auth.admin.updateUserById() memerlukan service_role key, jadi operasi ini
   dipindahkan ke Edge Function. Pemanggil wajib Admin aktif; password baru
   minimal 8 karakter dan tidak pernah dicatat ke log.

   Permintaan:  POST { id, password }
   Balasan:     { ok: true, id }
   ========================================================= */

import { corsHeaders, fail, json, requireAdmin, serviceClient } from '../_shared/admin.ts';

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

  const id = String(payload.id ?? '').trim();
  const password = String(payload.password ?? '');

  if (!/^[0-9a-f-]{36}$/i.test(id)) {
    return fail('Akun tidak ditemukan.', 'not-found', 404);
  }
  if (password.length < 8) {
    return fail('Password minimal 8 karakter.', 'password');
  }

  const supabase = serviceClient();

  const { data: target } = await supabase
    .from('profiles')
    .select('id, nama')
    .eq('id', id)
    .maybeSingle();
  if (!target) {
    return fail('Akun tidak ditemukan.', 'not-found', 404);
  }

  const { error } = await supabase.auth.admin.updateUserById(id, { password });
  if (error) {
    return fail(error.message, 'auth');
  }

  return json({ ok: true, id, nama: target.nama });
});
