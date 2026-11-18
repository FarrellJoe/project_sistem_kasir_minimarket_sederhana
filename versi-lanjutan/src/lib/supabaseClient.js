/* =========================================================
   supabaseClient.js — klien Supabase untuk versi-lanjutan
   ---------------------------------------------------------
   Backend dipilih lewat VITE_DATA_BACKEND (lihat .env.example):
     local    → src/lib/api-local.js (localStorage, bawaan)
     supabase → src/lib/api-supabase.js (PostgreSQL + Auth + RLS)

   Kunci anon aman berada di berkas build karena seluruh pembatasan
   ditegakkan Row Level Security di server (supabase/policies.sql).
   Kunci service_role TIDAK boleh dipakai di sini.
   ========================================================= */

const url = import.meta.env.VITE_SUPABASE_URL;
const anonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;
export const DATA_BACKEND = import.meta.env.VITE_DATA_BACKEND === 'supabase' ? 'supabase' : 'local';

export const hasSupabaseConfig = Boolean(url && anonKey);

export const supabaseUrl = url || '';
export const supabaseAnonKey = anonKey || '';
