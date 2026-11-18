/* =========================================================
   local-bootstrap.sql — tiruan lingkungan Supabase untuk uji lokal
   ---------------------------------------------------------
   HANYA untuk pengujian. Jangan dijalankan di proyek Supabase sungguhan:
   di sana role anon/authenticated/service_role, skema auth, dan
   auth.uid() sudah disediakan platform.

   Gunanya: menjalankan schema.sql, functions.sql, policies.sql, dan
   seed.sql pada Postgres biasa (PGlite) sehingga RLS dan RPC bisa diuji
   tanpa kredensial proyek.

   Catatan pgcrypto: PGlite tidak menyertakan pgcrypto, jadi crypt/gen_salt
   di sini adalah tiruan sederhana ('localstub$' + password). Uji lokal
   memverifikasi alur pemeriksaan password, bukan algoritme bcrypt-nya.
   ========================================================= */

do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then
    create role anon nologin;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then
    create role authenticated nologin;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then
    create role service_role nologin bypassrls;
  end if;
end;
$$;

create schema if not exists auth;

create table if not exists auth.users (
  id                 uuid primary key default gen_random_uuid(),
  instance_id        uuid,
  aud                text,
  role               text,
  email              text unique,
  encrypted_password text,
  email_confirmed_at timestamptz,
  raw_app_meta_data  jsonb,
  raw_user_meta_data jsonb,
  last_sign_in_at    timestamptz,
  created_at         timestamptz default now(),
  updated_at         timestamptz default now()
);

create table if not exists auth.identities (
  id               uuid primary key default gen_random_uuid(),
  user_id          uuid references auth.users(id) on delete cascade,
  provider_id      text,
  identity_data    jsonb,
  provider         text not null,
  last_sign_in_at  timestamptz,
  created_at       timestamptz default now(),
  updated_at       timestamptz default now(),
  unique (provider_id, provider)
);

/* Padanan auth.uid() Supabase: membaca sub dari klaim JWT. */
create or replace function auth.uid()
returns uuid
language sql
stable
as $$
  select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid;
$$;

/* Tiruan pgcrypto (lihat catatan di atas). */
create or replace function public.gen_salt(text)
returns text
language sql
immutable
as $$ select 'localstub'; $$;

create or replace function public.crypt(text, text)
returns text
language sql
immutable
as $$ select 'localstub$' || $1; $$;

grant usage on schema auth to anon, authenticated, service_role;
