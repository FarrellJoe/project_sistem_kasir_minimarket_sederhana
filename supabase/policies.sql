/* =========================================================
   policies.sql — Row Level Security Brahamart POS
   ---------------------------------------------------------
   Prinsip:
   - Authenticated boleh MEMBACA sesuai perannya.
   - Penulisan data bisnis (produk, transaksi, stok, pengguna) hanya lewat
     RPC SECURITY DEFINER di functions.sql, sehingga tidak ada policy
     INSERT/UPDATE untuk tabel tersebut.
   - Kecuali profiles: pengguna boleh memperbarui profilnya sendiri, dan
     trigger guard_profile_columns() mengunci kolom sensitif.
   - Tabel bantu (transaction_counters, discount_approvals, login_attempts)
     tidak punya policy sama sekali: RLS menyala berarti akses ditolak,
     hanya bisa disentuh fungsi definer.
   ========================================================= */

alter table public.profiles           enable row level security;
alter table public.categories         enable row level security;
alter table public.products           enable row level security;
alter table public.transactions       enable row level security;
alter table public.transaction_items  enable row level security;
alter table public.stock_movements    enable row level security;
alter table public.settings           enable row level security;
alter table public.transaction_counters enable row level security;
alter table public.discount_approvals   enable row level security;
alter table public.login_attempts       enable row level security;

/* ---------- profiles ---------- */

drop policy if exists profiles_select_self_or_admin on public.profiles;
create policy profiles_select_self_or_admin on public.profiles
  for select to authenticated
  using (id = auth.uid() or public.is_admin());

drop policy if exists profiles_update_self on public.profiles;
create policy profiles_update_self on public.profiles
  for update to authenticated
  using (id = auth.uid())
  with check (id = auth.uid());

drop policy if exists profiles_admin_write on public.profiles;
create policy profiles_admin_write on public.profiles
  for all to authenticated
  using (public.is_admin())
  with check (public.is_admin());

/* Kolom sensitif tidak boleh diubah pemilik akun sendiri. */
create or replace function public.guard_profile_columns()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if auth.uid() is not null and auth.uid() = old.id and not public.is_admin() then
    if new.role is distinct from old.role
       or new.is_active is distinct from old.is_active
       or new.username is distinct from old.username
       or new.staff_code is distinct from old.staff_code
       or new.email is distinct from old.email then
      raise exception 'Hanya Admin yang dapat mengubah peran, status, atau identitas akun.'
        using detail = 'forbidden';
    end if;
  end if;
  return new;
end;
$$;

drop trigger if exists profiles_guard on public.profiles;
create trigger profiles_guard before update on public.profiles
  for each row execute function public.guard_profile_columns();

/* ---------- categories ---------- */

drop policy if exists categories_select on public.categories;
create policy categories_select on public.categories
  for select to authenticated using (true);

drop policy if exists categories_admin_write on public.categories;
create policy categories_admin_write on public.categories
  for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

/* ---------- products ---------- */

/* Kasir hanya melihat produk aktif; Admin melihat semuanya (termasuk nonaktif). */
drop policy if exists products_select on public.products;
create policy products_select on public.products
  for select to authenticated
  using (is_active or public.is_admin());

drop policy if exists products_admin_write on public.products;
create policy products_admin_write on public.products
  for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

/* ---------- transactions ---------- */

drop policy if exists transactions_select on public.transactions;
create policy transactions_select on public.transactions
  for select to authenticated
  using (public.is_admin() or cashier_id = auth.uid());

/* ---------- transaction_items ---------- */

drop policy if exists transaction_items_select on public.transaction_items;
create policy transaction_items_select on public.transaction_items
  for select to authenticated
  using (exists (
    select 1 from public.transactions t
     where t.id = transaction_id
       and (public.is_admin() or t.cashier_id = auth.uid())
  ));

/* ---------- stock_movements ---------- */

drop policy if exists stock_movements_select on public.stock_movements;
create policy stock_movements_select on public.stock_movements
  for select to authenticated
  using (public.is_admin() or user_id = auth.uid());

/* ---------- settings ---------- */

drop policy if exists settings_select on public.settings;
create policy settings_select on public.settings
  for select to authenticated using (true);

drop policy if exists settings_admin_write on public.settings;
create policy settings_admin_write on public.settings
  for all to authenticated
  using (public.is_admin()) with check (public.is_admin());
