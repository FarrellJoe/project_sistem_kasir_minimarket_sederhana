/* =========================================================
   functions.sql — fungsi bantu dan RPC atomik Brahamart POS
   ---------------------------------------------------------
   Semua penulisan data bisnis melewati RPC di bawah ini. Komponen
   antarmuka tidak menulis tabel langsung; RLS hanya mengizinkan baca.
   Setiap RPC memakai SECURITY DEFINER + search_path tetap, lalu memeriksa
   peran sendiri, sehingga aturan bisnis tidak bisa dilewati dari klien.

   Konvensi galat (dibaca lapisan api.js lewat `error.details`):
     unauthorized | inactive | forbidden | stock | unavailable | empty |
     invalid-items | method | approval | locked | invalid | reason |
     stale | not-found | already-void | not-completed | duplicate
   ========================================================= */

/* ---------- bantu ---------- */

create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(
    (select p.role = 'admin' and p.is_active
       from public.profiles p
      where p.id = auth.uid()),
    false);
$$;

create or replace function public.current_profile()
returns jsonb
language sql
stable
security definer
set search_path = public
as $$
  select jsonb_build_object(
    'id',         p.id,
    'staffCode',  p.staff_code,
    'nama',       p.nama,
    'username',   p.username,
    'email',      p.email,
    'contact',    p.contact,
    'role',       p.role,
    'photo',      p.photo,
    'isActive',   p.is_active,
    'lastLoginAt', p.last_login_at,
    'createdAt',  p.created_at
  )
  from public.profiles p
  where p.id = auth.uid();
$$;

create or replace function public.touch_login()
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_row public.profiles;
begin
  if auth.uid() is null then
    raise exception 'Sesi tidak ditemukan.' using detail = 'unauthorized';
  end if;
  update public.profiles set last_login_at = now()
   where id = auth.uid()
  returning * into v_row;
  if not found then
    raise exception 'Profil pengguna tidak ditemukan.' using detail = 'unauthorized';
  end if;
  return jsonb_build_object('ok', true, 'lastLoginAt', v_row.last_login_at);
end;
$$;

/* ---------- pembatasan percobaan login (FR-01) ---------- */

/* Menerjemahkan username atau email menjadi email Auth, karena GoTrue
   melakukan sign-in dengan email. Dipanggil sebelum pengguna punya sesi.
   Sengaja tidak menyaring is_active: akun nonaktif harus tetap bisa
   ditemukan supaya aplikasi dapat menampilkan pesan "Akun tidak aktif"
   (dan langsung sign-out) alih-alih "kredensial salah". */
create or replace function public.login_email_for(p_identifier text)
returns text
language sql
stable
security definer
set search_path = public
as $$
  select p.email
    from public.profiles p
   where lower(p.username) = lower(trim(p_identifier))
      or lower(p.email) = lower(trim(p_identifier))
   limit 1;
$$;

create or replace function public.login_lock_status(p_identifier text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_row public.login_attempts;
begin
  select * into v_row from public.login_attempts where identifier = lower(trim(p_identifier));
  if not found or v_row.locked_until is null or v_row.locked_until <= now() then
    return jsonb_build_object('locked', false, 'minutesLeft', 0);
  end if;
  return jsonb_build_object(
    'locked', true,
    'minutesLeft', ceil(extract(epoch from (v_row.locked_until - now())) / 60)::int
  );
end;
$$;

create or replace function public.register_login_failure(p_identifier text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_row public.login_attempts;
begin
  insert into public.login_attempts (identifier, attempts, locked_until, updated_at)
  values (lower(trim(p_identifier)), 1, null, now())
  on conflict (identifier) do update
     set attempts = public.login_attempts.attempts + 1,
         locked_until = case when public.login_attempts.attempts + 1 >= 5
                             then now() + interval '5 minutes'
                             else public.login_attempts.locked_until end,
         updated_at = now()
  returning * into v_row;

  return jsonb_build_object(
    'attempts', v_row.attempts,
    'locked', v_row.locked_until is not null and v_row.locked_until > now(),
    'minutesLeft', case when v_row.locked_until is not null and v_row.locked_until > now()
                        then ceil(extract(epoch from (v_row.locked_until - now())) / 60)::int
                        else 0 end
  );
end;
$$;

create or replace function public.clear_login_failures(p_identifier text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  delete from public.login_attempts where identifier = lower(trim(p_identifier));
end;
$$;

/* ---------- persetujuan Admin untuk diskon > 10% (FR-14) ---------- */

create or replace function public.verify_admin_approval(p_identifier text, p_password text)
returns jsonb
language plpgsql
security definer
set search_path = public, auth, extensions
as $$
declare
  v_profile public.profiles;
  v_hash    text;
  v_token   uuid;
  v_lock    public.login_attempts;
begin
  if auth.uid() is null then
    raise exception 'Sesi tidak ditemukan.' using detail = 'unauthorized';
  end if;

  select * into v_lock from public.login_attempts where identifier = lower(trim(p_identifier));
  if found and v_lock.locked_until is not null and v_lock.locked_until > now() then
    raise exception 'Terlalu banyak percobaan. Coba lagi dalam % menit.',
      ceil(extract(epoch from (v_lock.locked_until - now())) / 60)::int
      using detail = 'locked';
  end if;

  select * into v_profile
    from public.profiles
   where lower(username) = lower(trim(p_identifier))
      or lower(email) = lower(trim(p_identifier));

  if found and v_profile.role = 'admin' and v_profile.is_active then
    select u.encrypted_password into v_hash from auth.users u where u.id = v_profile.id;
    if v_hash is not null and crypt(p_password, v_hash) = v_hash then
      insert into public.discount_approvals (approver_id, approver_name, session_user_id)
      values (v_profile.id, v_profile.nama, auth.uid())
      returning id into v_token;

      delete from public.login_attempts where identifier = lower(trim(p_identifier));
      return jsonb_build_object(
        'ok', true,
        'name', v_profile.nama,
        'token', v_token,
        'expiresAt', now() + interval '5 minutes'
      );
    end if;
  end if;

  perform public.register_login_failure(p_identifier);
  raise exception 'Username atau kata sandi Admin salah.' using detail = 'invalid';
end;
$$;

/* ---------- checkout: transaksi, item, stok, kartu stok (atomic) ---------- */

create or replace function public.checkout(p_payload jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid        uuid := auth.uid();
  v_profile    public.profiles;
  v_settings   jsonb;
  v_items      jsonb := coalesce(p_payload->'items', '[]'::jsonb);
  v_item       jsonb;
  v_product    public.products;
  v_tx_id      text;
  v_qty        integer;
  v_line_gross integer;
  v_line_disc  integer;
  v_gross      integer := 0;
  v_item_disc  integer := 0;
  v_subtotal   integer;
  v_dtype      text;
  v_dvalue     integer;
  v_tx_disc    integer := 0;
  v_total_raw  integer;
  v_total      integer;
  v_rounding   integer := 0;
  v_tax        integer := 0;
  v_vat        numeric := 0;
  v_method     text;
  v_received   integer;
  v_change     integer;
  v_disc_pct   numeric := 0;
  v_approval   public.discount_approvals;
  v_token      uuid;
  v_approved   text;
  v_result     jsonb;
begin
  if v_uid is null then
    raise exception 'Sesi tidak ditemukan.' using detail = 'unauthorized';
  end if;
  select * into v_profile from public.profiles where id = v_uid;
  if not found then
    raise exception 'Profil pengguna tidak ditemukan.' using detail = 'unauthorized';
  end if;
  if not v_profile.is_active then
    raise exception 'Akun tidak aktif.' using detail = 'inactive';
  end if;
  if jsonb_array_length(v_items) = 0 then
    raise exception 'Tambahkan produk sebelum memproses pembayaran.' using detail = 'empty';
  end if;

  v_method := coalesce(p_payload->>'paymentMethod', 'Tunai');
  if v_method not in ('Tunai', 'QRIS', 'Debit/Transfer') then
    raise exception 'Metode pembayaran tidak dikenal.' using detail = 'method';
  end if;

  select value into v_settings from public.settings where key = 'store';
  v_vat := coalesce((v_settings->>'vatRate')::numeric, 0);

  v_tx_id := public.next_transaction_id();

  insert into public.transactions (id, cashier_id, cashier_name, payment_method, total, received, status)
  values (v_tx_id, v_uid, v_profile.nama, v_method, 0, 0, 'selesai');

  /* Hitung ulang seluruh nominal dari harga di basis data; harga yang
     dikirim klien hanya dipakai untuk mencocokkan (deteksi harga berubah). */
  for v_item in select value from jsonb_array_elements(v_items) loop
    v_qty := coalesce((v_item->>'quantity')::int, 0);
    if v_qty < 1 then
      raise exception 'Jumlah item tidak valid.' using detail = 'invalid-items';
    end if;

    select * into v_product from public.products where id = (v_item->>'productId') for update;
    if not found then
      raise exception 'Produk tidak ditemukan.' using detail = 'unavailable';
    end if;
    if not v_product.is_active then
      raise exception 'Produk % sedang tidak dijual.', v_product.name using detail = 'unavailable';
    end if;
    if v_product.stock < v_qty then
      raise exception 'Stok % tidak mencukupi.', v_product.name using detail = 'stock';
    end if;
    if (v_item->>'price') is not null and (v_item->>'price')::int <> v_product.sale_price then
      raise exception 'Harga % berubah menjadi %.', v_product.name, v_product.sale_price
        using detail = 'changed';
    end if;

    v_line_gross := v_product.sale_price * v_qty;
    v_dtype  := nullif(v_item->>'discountType', '');
    v_dvalue := coalesce((v_item->>'discountValue')::int, 0);
    v_line_disc := 0;
    if v_dtype = 'nominal' and v_dvalue > 0 then
      v_line_disc := least(v_line_gross, v_dvalue * v_qty);
    elsif v_dtype = 'percent' and v_dvalue > 0 then
      v_line_disc := least(v_line_gross, round(v_line_gross * v_dvalue / 100.0)::int);
    end if;

    insert into public.transaction_items (
      transaction_id, product_id, name, sku, unit, price, quantity,
      discount, discount_type, discount_value, discount_approved_by,
      subtotal, purchase_price, category_id
    ) values (
      v_tx_id, v_product.id, v_product.name, v_product.code, v_product.unit,
      v_product.sale_price, v_qty, v_line_disc, v_dtype, v_dvalue, null,
      v_line_gross - v_line_disc, v_product.purchase_price, v_product.category_id
    );

    update public.products
       set stock = stock - v_qty
     where id = v_product.id;

    insert into public.stock_movements (
      product_id, type, quantity, stock_before, stock_after, reason, user_id, user_name
    ) values (
      v_product.id, 'penjualan', -v_qty, v_product.stock, v_product.stock - v_qty,
      v_tx_id, v_uid, v_profile.nama
    );

    v_gross := v_gross + v_line_gross;
    v_item_disc := v_item_disc + v_line_disc;
  end loop;

  v_subtotal := v_gross - v_item_disc;

  v_dtype  := nullif(p_payload->>'discountType', '');
  v_dvalue := coalesce((p_payload->>'discountValue')::int, 0);
  if v_dtype = 'nominal' and v_dvalue > 0 then
    v_tx_disc := least(v_subtotal, v_dvalue);
  elsif v_dtype = 'percent' and v_dvalue > 0 then
    v_tx_disc := least(v_subtotal, round(v_subtotal * v_dvalue / 100.0)::int);
  end if;

  /* Persetujuan Admin wajib bila diskon keseluruhan melebihi 10%. */
  if v_gross > 0 then
    v_disc_pct := (v_item_disc + v_tx_disc) * 100.0 / v_gross;
  end if;

  if v_disc_pct > 10 and not public.is_admin() then
    v_token := nullif(p_payload->>'approvalToken', '')::uuid;
    if v_token is null then
      raise exception 'Diskon di atas 10%% memerlukan persetujuan Admin.' using detail = 'approval';
    end if;
    select * into v_approval from public.discount_approvals where id = v_token for update;
    if not found
       or v_approval.used_at is not null
       or v_approval.expires_at < now()
       or v_approval.session_user_id <> v_uid then
      raise exception 'Persetujuan Admin tidak berlaku. Minta Admin memasukkan kembali kredensialnya.'
        using detail = 'approval';
    end if;
    update public.discount_approvals set used_at = now() where id = v_token;
    v_approved := v_approval.approver_name;
    update public.transaction_items
       set discount_approved_by = v_approved
     where transaction_id = v_tx_id and discount > 0;
  end if;

  v_total_raw := v_subtotal - v_tx_disc;
  if coalesce((v_settings->>'roundTo100')::boolean, false) then
    v_total := (round(v_total_raw / 100.0) * 100)::int;
    v_rounding := v_total - v_total_raw;
  else
    v_total := v_total_raw;
    v_rounding := 0;
  end if;

  if v_vat > 0 then
    v_tax := round(v_total - v_total / (1 + v_vat / 100.0))::int;
  end if;

  v_received := coalesce((p_payload->>'received')::int, 0);
  if v_method = 'Tunai' then
    if v_received < v_total then
      raise exception 'Uang diterima kurang Rp %.', to_char(v_total - v_received, 'FM999G999G999')
        using detail = 'change';
    end if;
    v_change := v_received - v_total;
  else
    v_received := v_total;
    v_change := 0;
  end if;

  update public.transactions
     set gross_subtotal = v_gross,
         item_discount = v_item_disc,
         transaction_discount = v_tx_disc,
         discount_type = v_dtype,
         discount_value = v_dvalue,
         discount_approved_by = v_approved,
         rounding = v_rounding,
         tax_included = v_tax,
         total = v_total,
         received = v_received,
         "change" = v_change
   where id = v_tx_id;

  select jsonb_build_object(
    'id', t.id,
    'createdAt', t.created_at,
    'cashierId', t.cashier_id,
    'cashierName', t.cashier_name,
    'paymentMethod', t.payment_method,
    'grossSubtotal', t.gross_subtotal,
    'itemDiscount', t.item_discount,
    'discount', t.transaction_discount,
    'discountType', t.discount_type,
    'discountValue', t.discount_value,
    'discountApprovedBy', t.discount_approved_by,
    'rounding', t.rounding,
    'taxIncluded', t.tax_included,
    'subtotal', t.gross_subtotal - t.item_discount,
    'total', t.total,
    'received', t.received,
    'change', t."change",
    'status', t.status,
    'items', coalesce((
      select jsonb_agg(jsonb_build_object(
        'productId', i.product_id,
        'name', i.name,
        'sku', i.sku,
        'unit', i.unit,
        'price', i.price,
        'quantity', i.quantity,
        'discount', i.discount,
        'discountType', i.discount_type,
        'discountValue', i.discount_value,
        'discountApprovedBy', i.discount_approved_by,
        'subtotal', i.subtotal,
        'purchasePrice', i.purchase_price,
        'categoryId', i.category_id) order by i.id)
      from public.transaction_items i where i.transaction_id = t.id), '[]'::jsonb)
  )
  into v_result
  from public.transactions t
  where t.id = v_tx_id;

  return v_result;
end;
$$;

/* ---------- void transaksi (FR-17) ---------- */

create or replace function public.void_transaction(p_id text, p_reason text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid     uuid := auth.uid();
  v_profile public.profiles;
  v_tx      public.transactions;
  v_item    public.transaction_items;
  v_product public.products;
  v_reason  text := nullif(trim(coalesce(p_reason, '')), '');
  v_count   integer := 0;
begin
  if v_uid is null then
    raise exception 'Sesi tidak ditemukan.' using detail = 'unauthorized';
  end if;
  if not public.is_admin() then
    raise exception 'Aksi void hanya dapat dilakukan oleh Admin.' using detail = 'forbidden';
  end if;
  if v_reason is null then
    raise exception 'Alasan pembatalan wajib diisi.' using detail = 'reason';
  end if;
  if length(v_reason) > 240 then
    raise exception 'Alasan pembatalan maksimal 240 karakter.' using detail = 'reason';
  end if;

  select * into v_tx from public.transactions where id = p_id for update;
  if not found then
    raise exception 'Transaksi tidak ditemukan.' using detail = 'not-found';
  end if;
  if v_tx.status = 'dibatalkan' then
    raise exception 'Transaksi ini sudah dibatalkan.' using detail = 'already-void';
  end if;

  select * into v_profile from public.profiles where id = v_uid;

  for v_item in select * from public.transaction_items where transaction_id = p_id loop
    select * into v_product from public.products where id = v_item.product_id for update;
    if not found then
      raise exception 'Produk % tidak ditemukan. Stok tidak diubah.', v_item.name
        using detail = 'not-found';
    end if;

    update public.products set stock = stock + v_item.quantity where id = v_product.id;

    insert into public.stock_movements (
      product_id, type, quantity, stock_before, stock_after, reason, user_id, user_name
    ) values (
      v_product.id, 'void', v_item.quantity, v_product.stock, v_product.stock + v_item.quantity,
      v_tx.id || ' · ' || v_reason, v_uid, v_profile.nama
    );

    v_count := v_count + v_item.quantity;
  end loop;

  update public.transactions
     set status = 'dibatalkan',
         void_reason = v_reason,
         voided_at = now(),
         voided_by = v_uid,
         voided_by_name = v_profile.nama
   where id = p_id
  returning * into v_tx;

  return jsonb_build_object(
    'id', v_tx.id,
    'status', v_tx.status,
    'voidReason', v_tx.void_reason,
    'voidedAt', v_tx.voided_at,
    'voidedByName', v_tx.voided_by_name,
    'restoredQuantity', v_count
  );
end;
$$;

/* ---------- penyesuaian stok manual (FR-10) ---------- */

create or replace function public.adjust_stock(p_payload jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid      uuid := auth.uid();
  v_profile  public.profiles;
  v_product  public.products;
  v_action   text := coalesce(p_payload->>'action', 'add');
  v_amount   integer := coalesce((p_payload->>'amount')::int, 0);
  v_reason   text := nullif(trim(coalesce(p_payload->>'reason', '')), '');
  v_note     text := nullif(trim(coalesce(p_payload->>'note', '')), '');
  v_expected integer := nullif(p_payload->>'expectedStock', '')::int;
  v_after    integer;
  v_type     text;
begin
  if v_uid is null then
    raise exception 'Sesi tidak ditemukan.' using detail = 'unauthorized';
  end if;
  if not public.is_admin() then
    raise exception 'Hanya Admin yang dapat menyesuaikan stok.' using detail = 'forbidden';
  end if;
  if v_reason is null then
    raise exception 'Alasan penyesuaian wajib dipilih.' using detail = 'reason';
  end if;
  if v_action not in ('add', 'reduce', 'correction') then
    raise exception 'Jenis penyesuaian tidak dikenal.' using detail = 'action';
  end if;
  if v_action in ('add', 'reduce') and v_amount < 1 then
    raise exception 'Jumlah perubahan harus bilangan bulat positif.' using detail = 'amount';
  end if;
  if v_action = 'correction' and v_amount < 0 then
    raise exception 'Stok fisik tidak boleh negatif.' using detail = 'amount';
  end if;

  select * into v_product from public.products where id = (p_payload->>'productId') for update;
  if not found then
    raise exception 'Produk tidak ditemukan.' using detail = 'not-found';
  end if;
  if v_expected is not null and v_expected <> v_product.stock then
    raise exception 'Stok % sudah berubah menjadi %. Muat ulang halaman.',
      v_product.name, v_product.stock using detail = 'stale';
  end if;

  v_after := case v_action
               when 'add'        then v_product.stock + v_amount
               when 'reduce'     then v_product.stock - v_amount
               else v_amount
             end;
  if v_after < 0 then
    raise exception 'Stok % tidak boleh negatif.', v_product.name using detail = 'negative';
  end if;

  v_type := case v_action when 'add' then 'masuk' else 'koreksi' end;

  update public.products set stock = v_after where id = v_product.id;

  select * into v_profile from public.profiles where id = v_uid;

  insert into public.stock_movements (
    product_id, type, quantity, stock_before, stock_after, reason, user_id, user_name
  ) values (
    v_product.id, v_type, v_after - v_product.stock, v_product.stock, v_after,
    case when v_note is null then v_reason else v_reason || ' · ' || v_note end,
    v_uid, v_profile.nama
  );

  return jsonb_build_object(
    'ok', true,
    'productId', v_product.id,
    'stockBefore', v_product.stock,
    'stockAfter', v_after
  );
end;
$$;

/* ---------- profil sendiri (FR-19) ---------- */

create or replace function public.update_profile(p_nama text, p_contact text, p_photo text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_nama text := nullif(trim(coalesce(p_nama, '')), '');
  v_row  public.profiles;
begin
  if auth.uid() is null then
    raise exception 'Sesi tidak ditemukan.' using detail = 'unauthorized';
  end if;
  if v_nama is null then
    raise exception 'Nama wajib diisi.' using detail = 'name';
  end if;
  if length(v_nama) > 80 then
    raise exception 'Nama maksimal 80 karakter.' using detail = 'name';
  end if;

  update public.profiles
     set nama = v_nama,
         contact = nullif(trim(coalesce(p_contact, '')), ''),
         photo = nullif(p_photo, '')
   where id = auth.uid()
  returning * into v_row;

  return jsonb_build_object(
    'id', v_row.id,
    'nama', v_row.nama,
    'contact', v_row.contact,
    'photo', v_row.photo,
    'email', v_row.email,
    'role', v_row.role,
    'staffCode', v_row.staff_code
  );
end;
$$;

/* ---------- hak eksekusi ---------- */

revoke all on function public.next_transaction_id() from public, anon;
revoke all on function public.is_admin() from public, anon;
revoke all on function public.current_profile() from public, anon;
revoke all on function public.touch_login() from public, anon;
revoke all on function public.verify_admin_approval(text, text) from public, anon;
revoke all on function public.checkout(jsonb) from public, anon;
revoke all on function public.void_transaction(text, text) from public, anon;
revoke all on function public.adjust_stock(jsonb) from public, anon;
revoke all on function public.update_profile(text, text, text) from public, anon;

grant execute on function public.next_transaction_id() to authenticated;
grant execute on function public.is_admin() to authenticated;
grant execute on function public.current_profile() to authenticated;
grant execute on function public.touch_login() to authenticated;
grant execute on function public.verify_admin_approval(text, text) to authenticated;
grant execute on function public.checkout(jsonb) to authenticated;
grant execute on function public.void_transaction(text, text) to authenticated;
grant execute on function public.adjust_stock(jsonb) to authenticated;
grant execute on function public.update_profile(text, text, text) to authenticated;

/* Pembatasan login harus bisa dipanggil sebelum pengguna punya sesi. */
grant execute on function public.login_lock_status(text) to anon, authenticated;
grant execute on function public.register_login_failure(text) to anon, authenticated;
grant execute on function public.clear_login_failures(text) to anon, authenticated;
grant execute on function public.login_email_for(text) to anon, authenticated;
