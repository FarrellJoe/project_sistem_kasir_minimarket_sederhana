/* =========================================================
   seed.sql — data awal Brahamart POS
   ---------------------------------------------------------
   Isi: 2 akun Auth (Admin + Kasir), 2 profil, 6 kategori, 30 produk,
   dan satu baris pengaturan toko.

   Akun contoh:
     admin@brahamart.test / admin123  → ADM-0101 (Rina Pratama, admin)
     kasir@brahamart.test / kasir123  → KSR-0881 (Siti Aminah, kasir)
   Login aplikasi menerima username ('admin', 'kasir') maupun email; lihat
   public.login_email_for().

   Skrip ini idempoten: aman dijalankan ulang (`on conflict do nothing`).
   ========================================================= */

set search_path = public, extensions;

/* ---------- akun Auth ---------- */

do $$
declare
  v_admin constant uuid := '11111111-1111-4111-8111-111111111111';
  v_kasir constant uuid := '22222222-2222-4222-8222-222222222222';
begin
  if exists (select 1 from auth.users where id = v_admin) then
    raise notice 'Akun seed sudah ada, dilewati.';
    return;
  end if;

  insert into auth.users (
    instance_id, id, aud, role, email, encrypted_password,
    email_confirmed_at, created_at, updated_at,
    raw_app_meta_data, raw_user_meta_data
  ) values
    ('00000000-0000-0000-0000-000000000000', v_admin, 'authenticated', 'authenticated',
     'admin@brahamart.test', crypt('admin123', gen_salt('bf')), now(), now(), now(),
     '{"provider":"email","providers":["email"]}'::jsonb, '{"nama":"Rina Pratama"}'::jsonb),
    ('00000000-0000-0000-0000-000000000000', v_kasir, 'authenticated', 'authenticated',
     'kasir@brahamart.test', crypt('kasir123', gen_salt('bf')), now(), now(), now(),
     '{"provider":"email","providers":["email"]}'::jsonb, '{"nama":"Siti Aminah"}'::jsonb);

  insert into auth.identities (id, provider_id, user_id, identity_data, provider, last_sign_in_at, created_at, updated_at)
  values
    (gen_random_uuid(), 'admin@brahamart.test', v_admin,
     jsonb_build_object('sub', v_admin::text, 'email', 'admin@brahamart.test'), 'email', now(), now(), now()),
    (gen_random_uuid(), 'kasir@brahamart.test', v_kasir,
     jsonb_build_object('sub', v_kasir::text, 'email', 'kasir@brahamart.test'), 'email', now(), now(), now());
end;
$$;

/* ---------- profil ---------- */

insert into public.profiles (id, staff_code, nama, username, email, role, is_active, contact, photo)
values
  ('11111111-1111-4111-8111-111111111111', 'ADM-0101', 'Rina Pratama', 'admin',
   'admin@brahamart.test', 'admin', true, '0812-1000-0101', null),
  ('22222222-2222-4222-8222-222222222222', 'KSR-0881', 'Siti Aminah', 'kasir',
   'kasir@brahamart.test', 'kasir', true, '0812-2000-0881', null)
on conflict (id) do nothing;

/* ---------- kategori (6) ---------- */

insert into public.categories (id, name) values
  ('makanan-instan', 'Makanan Instan'),
  ('minuman',        'Minuman'),
  ('makanan-ringan', 'Makanan Ringan'),
  ('roti',           'Roti'),
  ('minyak-bumbu',   'Minyak & Bumbu'),
  ('perlengkapan',   'Perlengkapan')
on conflict (id) do nothing;

/* ---------- produk (30) ---------- */

insert into public.products (
  id, code, barcode, name, category_id, purchase_price, sale_price,
  stock, min_stock, unit, is_active, emoji
) values
  ('indomie',      'SKU-89912345', '89912345', 'Indomie Goreng Original 85g',   'makanan-instan', 2400,  3000,  120, 10, 'pcs',   true, '🍜'),
  ('aqua',         'SKU-89954321', '89954321', 'Aqua Air Mineral 600ml',        'minuman',        2500,  4000,    8, 10, 'pcs',   true, '💧'),
  ('chitato',      'SKU-89987654', '89987654', 'Chitato Sapi Panggang 68gr',    'makanan-ringan', 4200,  5500,   24,  8, 'pcs',   true, '🥔'),
  ('plastic',      'SKU-87123456', '87123456', 'Kantong Plastik M',             'perlengkapan',    250,   500,  200, 20, 'pcs',   true, '🛍️'),
  ('tea',          'SKU-88811111', '88811111', 'Teh Pucuk 350ml',               'minuman',        2800,  3500,   30, 10, 'pcs',   true, '🧃'),
  ('bread',        'SKU-88822222', '88822222', 'Roti Sari Roti',                'roti',           4500,  6000,   15,  5, 'pack',  true, '🍞'),
  ('lighter',      'SKU-77711222', '77711222', 'Korek Gas Tokai',               'perlengkapan',   1800,  3000,   10,  5, 'pcs',   true, '🔥'),
  ('sugar',        'SKU-89933441', '89933441', 'Gula Pasir Gulaku 1kg',         'minyak-bumbu',  14500, 17000,    0,  8, 'pack',  true, '🧂'),
  ('oil',          'SKU-89955220', '89955220', 'Minyak Goreng Bimoli 2L',       'minyak-bumbu',  33000, 38000,    2,  5, 'pouch', true, '🧴'),
  ('mie-soto',     'SKU-89912346', '89912346', 'Mie Sedap Soto 75g',            'makanan-instan', 2300,  2900,   90, 10, 'pcs',   true, '🍜'),
  ('popmie-ayam',  'SKU-89912347', '89912347', 'Pop Mie Ayam 75g',              'makanan-instan', 5500,  7000,   60, 10, 'pcs',   true, '🍲'),
  ('sarimi-kari',  'SKU-89912348', '89912348', 'Sarimi Isi 2 Kari Ayam',        'makanan-instan', 3100,  3900,   54, 10, 'pcs',   true, '🍜'),
  ('indomilk',     'SKU-89954322', '89954322', 'Indomilk Susu UHT 250ml',       'minuman',        4500,  6000,   40,  8, 'pcs',   true, '🥛'),
  ('tehbotol',     'SKU-88811112', '88811112', 'Teh Botol Sosro 350ml',         'minuman',        3200,  4500,   35, 10, 'pcs',   true, '🍵'),
  ('coca-cola',    'SKU-89954323', '89954323', 'Coca-Cola 390ml',               'minuman',        3900,  5500,   24,  8, 'pcs',   true, '🥤'),
  ('pulpy',        'SKU-89954324', '89954324', 'Pulpy Orange 350ml',            'minuman',        4500,  6000,   18,  6, 'pcs',   true, '🍊'),
  ('taro',         'SKU-89987655', '89987655', 'Taro Net Seaweed 70gr',         'makanan-ringan', 4000,  5000,   30,  8, 'pcs',   true, '🍟'),
  ('qtela',        'SKU-89987656', '89987656', 'Qtela Singkong Balado 60gr',    'makanan-ringan', 4500,  6000,   22,  8, 'pcs',   true, '🍠'),
  ('oreo',         'SKU-89987657', '89987657', 'Oreo Original 133gr',           'makanan-ringan', 6500,  8500,   26,  8, 'pack',  true, '🍪'),
  ('bengbeng',     'SKU-89987658', '89987658', 'Beng-Beng 20gr',                'makanan-ringan', 1800,  2500,   45, 10, 'pcs',   true, '🍫'),
  ('roti-tawar',   'SKU-88822223', '88822223', 'Sari Roti Tawar Special',       'roti',           9500, 12500,   12,  4, 'pack',  true, '🍞'),
  ('roti-kasur',   'SKU-88822224', '88822224', 'Sari Roti Kasur Coklat',        'roti',           3000,  4500,   20,  5, 'pcs',   true, '🥐'),
  ('kecap-manis',  'SKU-89933442', '89933442', 'Kecap Manis Bango 275ml',       'minyak-bumbu',   8000, 10500,   18,  5, 'botol', true, '🍯'),
  ('saus-sambal',  'SKU-89933443', '89933443', 'Saus Sambal ABC 135ml',         'minyak-bumbu',   4500,  6000,   20,  5, 'botol', true, '🌶️'),
  ('garam',        'SKU-89933444', '89933444', 'Garam Beryodium 250gr',         'minyak-bumbu',   3500,  5000,   25,  6, 'pack',  true, '🧂'),
  ('sabun',        'SKU-87123457', '87123457', 'Sabun Lifebuoy 75gr',           'perlengkapan',   3200,  4500,   30,  8, 'pcs',   true, '🧼'),
  ('pasta-gigi',   'SKU-87123458', '87123458', 'Pepsodent 120gr',               'perlengkapan',   9000, 12000,   15,  5, 'pcs',   true, '🪥'),
  ('tisu',         'SKU-87123459', '87123459', 'Tisu Paseo 250 lembar',         'perlengkapan',   7000,  9500,   20,  5, 'pack',  true, '🧻'),
  ('baterai',      'SKU-87123460', '87123460', 'Baterai ABC AA (2 pcs)',        'perlengkapan',   5000,  7500,   24,  6, 'pack',  true, '🔋'),
  ('tissue-basah', 'SKU-87123461', '87123461', 'Tisu Basah Merries 50 lembar',  'perlengkapan',   6000,  8000,   18,  5, 'pack',  true, '🧴')
on conflict (id) do nothing;

/* ---------- pengaturan toko ---------- */

insert into public.settings (key, value) values (
  'store',
  jsonb_build_object(
    'storeName', 'Brahamart',
    'storeAddress', 'Jl. Contoh No. 1, Bandung',
    'storePhone', '0812-0000-1234',
    'receiptFooter', 'Terima kasih telah berbelanja',
    'receiptPaperSize', '80',
    'vatRate', 11,
    'roundTo100', false,
    'defaultMinStock', 10,
    'paymentMethods', jsonb_build_array('Tunai', 'QRIS', 'Debit/Transfer')
  )
)
on conflict (key) do nothing;
