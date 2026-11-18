/* =========================================================
   _shared/admin.ts — CORS dan penjagaan peran untuk Edge Function
   ---------------------------------------------------------
   Dipakai admin-create-user dan admin-reset-password. Fungsi-fungsi ini
   memegang service_role key, jadi setiap permintaan wajib datang dari
   Admin aktif yang terautentikasi — diperiksa memakai JWT pemanggil
   (bukan service key), sehingga RLS tetap berlaku saat pemeriksaan.
   ========================================================= */

import { createClient } from 'npm:@supabase/supabase-js@2';

export const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};

export function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...corsHeaders, 'Content-Type': 'application/json' },
  });
}

export function fail(message: string, code: string, status = 400): Response {
  return json({ error: message, code }, status);
}

export function env(name: string): string {
  const value = Deno.env.get(name);
  if (!value) throw new Error('Variabel lingkungan ' + name + ' belum diisi.');
  return value;
}

/* Klien dengan hak penuh. Hanya boleh dipakai setelah requireAdmin() lolos. */
export function serviceClient() {
  return createClient(env('SUPABASE_URL'), env('SUPABASE_SERVICE_ROLE_KEY'), {
    auth: { persistSession: false, autoRefreshToken: false },
  });
}

/* Memastikan pemanggil adalah Admin aktif. Mengembalikan Response galat
   bila tidak, atau null bila lolos. */
export async function requireAdmin(req: Request): Promise<Response | null> {
  const authHeader = req.headers.get('Authorization') ?? '';
  if (!authHeader.startsWith('Bearer ')) {
    return fail('Sesi tidak ditemukan.', 'unauthorized', 401);
  }

  const caller = createClient(env('SUPABASE_URL'), env('SUPABASE_ANON_KEY'), {
    global: { headers: { Authorization: authHeader } },
    auth: { persistSession: false, autoRefreshToken: false },
  });

  const { data: userData, error: userError } = await caller.auth.getUser();
  if (userError || !userData?.user) {
    return fail('Sesi tidak ditemukan.', 'unauthorized', 401);
  }

  const { data: profile } = await caller
    .from('profiles')
    .select('id, role, is_active')
    .eq('id', userData.user.id)
    .maybeSingle();

  if (!profile || profile.role !== 'admin' || !profile.is_active) {
    return fail('Hanya Admin aktif yang dapat melakukan tindakan ini.', 'forbidden', 403);
  }

  return null;
}

/* Kode staf berikutnya: ADM-0101 → ADM-0102, KSR-0881 → KSR-0882. */
export async function nextStaffCode(role: 'admin' | 'kasir'): Promise<string> {
  const prefix = role === 'admin' ? 'ADM-01' : 'KSR-08';
  const supabase = serviceClient();

  const { data } = await supabase
    .from('profiles')
    .select('staff_code')
    .like('staff_code', prefix + '%')
    .order('staff_code', { ascending: false })
    .limit(1);

  const last = data?.[0]?.staff_code ?? '';
  const sequence = Number.parseInt(last.slice(prefix.length), 10);
  const next = Number.isFinite(sequence) ? sequence + 1 : 1;
  return prefix + String(next).padStart(2, '0');
}
