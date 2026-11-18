/* =========================================================
   schema.sql — Brahamart POS, skema PostgreSQL untuk Supabase
   ---------------------------------------------------------
   Urutan eksekusi: schema.sql → functions.sql → policies.sql → seed.sql
   (policies.sql memakai public.is_admin() dari functions.sql)
   Padanan tabel mengikuti SRS Bab 6.3; nama kolom memakai snake_case,
   pemetaan ke nama field aplikasi ada di SRS Bab 8.2.

   Catatan desain:
   - products.id dan categories.id bertipe text karena aplikasi memakai
     slug stabil ('indomie', 'makanan-instan') yang juga dirujuk seed.
   - transactions.id memakai nomor transaksi TRX-YYYYMMDD-NNNN, dibuat
     oleh next_transaction_id() agar unik walau dua kasir menyimpan
     bersamaan.
   - Semua nominal disimpan sebagai integer rupiah (tanpa sen), sesuai
     kebijakan pembulatan aplikasi.
   - Password tidak disimpan di tabel aplikasi; ditangani Supabase Auth
     (auth.users). Tabel public.profiles hanya memuat data profil.
   ========================================================= */

/* pgcrypto dipakai seed.sql (crypt/gen_salt) dan verify_admin_approval().
   Di Supabase ekstensi ini sudah tersedia; blok ini membuatnya bila belum,
   dan hanya memberi peringatan bila server tidak menyediakannya (mis. saat
   pengujian lokal dengan Postgres tanpa kontribusi). */
do $$
begin
  begin
    create extension if not exists pgcrypto;
  exception when others then
    raise notice 'pgcrypto tidak tersedia di server ini (%); fungsi crypt/gen_salt harus disediakan terpisah.', sqlerrm;
  end;
end;
$$;

/* ---------- Fungsi bantu: updated_at ---------- */
create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

/* ---------- profiles (padanan auth.users) ---------- */
create table if not exists public.profiles (
  id            uuid primary key references auth.users(id) on delete cascade,
  staff_code    text not null unique,
  nama          text not null,
  username      text not null unique,
  email         text not null unique,
  role          text not null default 'kasir' check (role in ('admin', 'kasir')),
  is_active     boolean not null default true,
  contact       text,
  photo         text,
  last_login_at timestamptz,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);

create index if not exists profiles_role_idx on public.profiles (role) where is_active;

/* ---------- categories ---------- */
create table if not exists public.categories (
  id         text primary key,
  name       text not null unique,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

/* ---------- products ---------- */
create table if not exists public.products (
  id             text primary key,
  code           text not null unique,
  barcode        text,
  name           text not null,
  category_id    text not null references public.categories(id) on delete restrict,
  purchase_price integer not null default 0 check (purchase_price >= 0),
  sale_price     integer not null default 0 check (sale_price >= 0),
  stock          integer not null default 0 check (stock >= 0),
  min_stock      integer not null default 0 check (min_stock >= 0),
  unit           text not null default 'pcs',
  is_active      boolean not null default true,
  emoji          text default '📦',
  thumb          text,
  image          text,
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now()
);

create index if not exists products_category_idx on public.products (category_id);
create index if not exists products_active_idx on public.products (is_active);
create unique index if not exists products_barcode_idx on public.products (barcode) where barcode is not null;

/* ---------- transactions ---------- */
create table if not exists public.transactions (
  id                     text primary key,
  cashier_id             uuid not null references public.profiles(id),
  cashier_name           text not null,
  payment_method         text not null check (payment_method in ('Tunai', 'QRIS', 'Debit/Transfer')),
  gross_subtotal         integer not null default 0 check (gross_subtotal >= 0),
  item_discount          integer not null default 0 check (item_discount >= 0),
  transaction_discount   integer not null default 0 check (transaction_discount >= 0),
  discount_type          text check (discount_type in ('nominal', 'percent')),
  discount_value         integer check (discount_value >= 0),
  discount_approved_by   text,
  rounding               integer not null default 0,
  tax_included           integer not null default 0 check (tax_included >= 0),
  total                  integer not null check (total >= 0),
  received               integer not null check (received >= 0),
  "change"               integer not null default 0,
  status                 text not null default 'selesai' check (status in ('selesai', 'dibatalkan')),
  void_reason            text,
  voided_at              timestamptz,
  voided_by              uuid references public.profiles(id),
  voided_by_name         text,
  created_at             timestamptz not null default now()
);

create index if not exists transactions_created_idx on public.transactions (created_at desc);
create index if not exists transactions_cashier_idx on public.transactions (cashier_id, created_at desc);

/* ---------- transaction_items ---------- */
create table if not exists public.transaction_items (
  id                    bigserial primary key,
  transaction_id        text not null references public.transactions(id) on delete cascade,
  product_id            text not null references public.products(id),
  name                  text not null,
  sku                   text,
  unit                  text,
  price                 integer not null check (price >= 0),
  quantity              integer not null check (quantity > 0),
  discount              integer not null default 0 check (discount >= 0),
  discount_type         text check (discount_type in ('nominal', 'percent')),
  discount_value        integer check (discount_value >= 0),
  discount_approved_by  text,
  subtotal              integer not null check (subtotal >= 0),
  purchase_price        integer not null default 0 check (purchase_price >= 0),
  category_id           text
);

create index if not exists transaction_items_tx_idx on public.transaction_items (transaction_id);
create index if not exists transaction_items_product_idx on public.transaction_items (product_id);

/* ---------- stock_movements ---------- */
create table if not exists public.stock_movements (
  id           bigserial primary key,
  product_id   text not null references public.products(id),
  type         text not null check (type in ('penjualan', 'void', 'masuk', 'koreksi')),
  quantity     integer not null,
  stock_before integer not null,
  stock_after  integer not null,
  reason       text not null,
  user_id      uuid references public.profiles(id),
  user_name    text,
  created_at   timestamptz not null default now()
);

create index if not exists stock_movements_product_idx on public.stock_movements (product_id, created_at desc);

/* ---------- settings (key-value) ---------- */
create table if not exists public.settings (
  key        text primary key,
  value      jsonb not null,
  updated_at timestamptz not null default now()
);

/* ---------- penghitung nomor transaksi harian ---------- */
create table if not exists public.transaction_counters (
  day         date primary key,
  last_number integer not null default 0
);

/* ---------- persetujuan diskon (diterbitkan verify_admin_approval) ---------- */
create table if not exists public.discount_approvals (
  id            uuid primary key default gen_random_uuid(),
  approver_id   uuid not null references public.profiles(id),
  approver_name text not null,
  session_user_id uuid not null references public.profiles(id),
  created_at    timestamptz not null default now(),
  expires_at    timestamptz not null default now() + interval '5 minutes',
  used_at       timestamptz
);

create index if not exists discount_approvals_session_idx on public.discount_approvals (session_user_id, created_at desc);

/* ---------- pembatasan percobaan login (FR-01: 5 kali / 5 menit) ---------- */
create table if not exists public.login_attempts (
  identifier   text primary key,
  attempts     integer not null default 0,
  locked_until timestamptz,
  updated_at   timestamptz not null default now()
);

/* Nomor transaksi berikutnya. Aman untuk pemakaian bersamaan karena
   UPDATE ... RETURNING mengunci baris harian sebelum nomor dipakai. */
create or replace function public.next_transaction_id()
returns text
language plpgsql
security definer
set search_path = public
as $$
declare
  v_day  date := (now() at time zone 'Asia/Jakarta')::date;
  v_next integer;
begin
  insert into public.transaction_counters (day, last_number)
  values (v_day, 1)
  on conflict (day) do update set last_number = public.transaction_counters.last_number + 1
  returning last_number into v_next;

  return 'TRX-' || to_char(v_day, 'YYYYMMDD') || '-' || lpad(v_next::text, 4, '0');
end;
$$;

/* ---------- trigger updated_at ---------- */
drop trigger if exists profiles_touch on public.profiles;
create trigger profiles_touch before update on public.profiles
  for each row execute function public.set_updated_at();

drop trigger if exists categories_touch on public.categories;
create trigger categories_touch before update on public.categories
  for each row execute function public.set_updated_at();

drop trigger if exists products_touch on public.products;
create trigger products_touch before update on public.products
  for each row execute function public.set_updated_at();

drop trigger if exists settings_touch on public.settings;
create trigger settings_touch before update on public.settings
  for each row execute function public.set_updated_at();
