/* =========================================================
   api-supabase.js — lapisan layanan dengan backend Supabase
   ---------------------------------------------------------
   Bentuk ekspor, argumen, dan objek hasilnya sama dengan api-local.js
   sehingga komponen tidak perlu diubah. Yang berbeda hanya sumber data:
   tabel PostgreSQL + RPC (supabase/functions.sql) + Supabase Auth.

   Aturan yang ditegakkan server dan tidak diduplikasi di sini:
   total/kembalian/PPN dihitung ulang, diskon > 10% butuh token persetujuan
   Admin, void hanya Admin, penyesuaian stok dengan compare-and-set.
   ========================================================= */

import { DEFAULT_SETTINGS } from './storage';
import { hasSupabaseConfig, supabaseAnonKey, supabaseUrl } from './supabaseClient';
import { todayKey } from './format';

/* supabase-js dimuat dinamis di dalam modul ini. api.js hanya mengimpor
   berkas ini ketika VITE_DATA_BACKEND=supabase, sehingga bundle utama
   (jalur localStorage) tetap ringkas. */
const { createClient } = await import('@supabase/supabase-js');

const supabase = hasSupabaseConfig
  ? createClient(supabaseUrl, supabaseAnonKey, {
      auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false },
    })
  : null;

export { buildReport } from './api-local';

export const DISCOUNT_APPROVAL_PERCENT = 10;

const SESSION_MINUTES = 30;
const SESSION_KEY = 'kasir_session'; // kunci sama agar App.jsx tidak berubah

/* Token persetujuan diskon dari verifyAdminApproval() yang belum dipakai.
   Disimpan di memori modul, bukan di localStorage, dan hanya berlaku untuk
   sesi ini (server juga memeriksa pemilik token + masa berlaku 5 menit). */
let pendingApproval = null;

const fail = (message, code) => {
  const error = new Error(message);
  if (code) error.code = code;
  throw error;
};

function client() {
  if (!supabase) {
    fail('Backend Supabase belum dikonfigurasi. Isi VITE_SUPABASE_URL dan VITE_SUPABASE_ANON_KEY.', 'config');
  }
  return supabase;
}

async function rpc(name, args) {
  const { data, error } = await client().rpc(name, args || undefined);
  if (error) {
    const wrapped = new Error(error.message || 'Permintaan ke server gagal.');
    wrapped.code = error.details || error.code || 'rpc';
    throw wrapped;
  }
  return data;
}

async function selectTable(table, columns, order) {
  let query = client().from(table).select(columns || '*');
  if (order) query = query.order(order.column, { ascending: order.ascending !== false });
  const { data, error } = await query;
  if (error) {
    const wrapped = new Error(error.message);
    wrapped.code = error.details || error.code || 'query';
    throw wrapped;
  }
  return data || [];
}

/* ---------- pemetaan baris → bentuk aplikasi ---------- */

const productFromRow = (row) => ({
  id: row.id,
  code: row.code,
  barcode: row.barcode || '',
  name: row.name,
  categoryId: row.category_id,
  purchasePrice: row.purchase_price,
  salePrice: row.sale_price,
  stock: row.stock,
  minStock: row.min_stock,
  unit: row.unit,
  isActive: row.is_active,
  emoji: row.emoji || '📦',
  thumb: row.thumb || '',
  image: row.image || '',
  createdAt: row.created_at,
  updatedAt: row.updated_at,
});

const itemFromRow = (row) => ({
  productId: row.product_id,
  name: row.name,
  sku: row.sku || '',
  unit: row.unit || 'pcs',
  price: row.price,
  quantity: row.quantity,
  discount: row.discount || 0,
  discountType: row.discount_type || '',
  discountValue: row.discount_value || 0,
  discountApprovedBy: row.discount_approved_by || '',
  subtotal: row.subtotal,
  purchasePrice: row.purchase_price,
  categoryId: row.category_id || '',
});

const transactionFromRow = (row) => ({
  id: row.id,
  createdAt: row.created_at,
  cashierId: row.cashier_id,
  cashierName: row.cashier_name,
  paymentMethod: row.payment_method,
  grossSubtotal: row.gross_subtotal,
  subtotal: row.gross_subtotal - row.item_discount,
  itemDiscount: row.item_discount,
  discount: row.transaction_discount,
  totalDiscount: row.item_discount + row.transaction_discount,
  discountType: row.discount_type || '',
  discountValue: row.discount_value || 0,
  discountApprovedBy: row.discount_approved_by || '',
  rounding: row.rounding,
  taxIncluded: row.tax_included,
  total: row.total,
  received: row.received,
  change: row.change,
  status: row.status,
  voidReason: row.void_reason || '',
  voidedAt: row.voided_at,
  voidedByName: row.voided_by_name || '',
  items: Array.isArray(row.transaction_items) ? row.transaction_items.map(itemFromRow) : [],
});

const userFromRow = (row) => ({
  id: row.id,
  staffCode: row.staff_code,
  nama: row.nama,
  username: row.username,
  email: row.email,
  contact: row.contact || '',
  role: row.role,
  isActive: row.is_active,
  photo: row.photo || '',
  lastLoginAt: row.last_login_at,
  createdAt: row.created_at,
});

const settingsFromRow = (row) => ({ ...DEFAULT_SETTINGS, ...(row?.value || {}) });

/* ---------- sesi ---------- */

const readMirror = () => {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch (error) {
    return null;
  }
};

const writeMirror = (session) => {
  localStorage.setItem(SESSION_KEY, JSON.stringify(session));
};

/* Sesi aplikasi tetap berumur 30 menit tanpa aktivitas (NFR-03), walaupun
   token Supabase punya umurnya sendiri. Tanpa cermin lokal ini, timer idle
   di App.jsx tidak punya acuan. */
export async function getSession() {
  const session = readMirror();
  if (!session) return null;
  if (!Number.isFinite(session.expiresAt) || session.expiresAt <= Date.now()) {
    localStorage.removeItem(SESSION_KEY);
    await client().auth.signOut().catch(() => {});
    return null;
  }
  return session;
}

export async function touchSession() {
  const session = readMirror();
  if (!session) return null;
  const now = Date.now();
  if (!Number.isFinite(session.expiresAt) || session.expiresAt <= now) {
    localStorage.removeItem(SESSION_KEY);
    return null;
  }
  const next = { ...session, lastActivityAt: now, expiresAt: now + SESSION_MINUTES * 60000 };
  writeMirror(next);
  return next;
}

export async function login({ identifier, password }) {
  const key = String(identifier || '').trim();

  const lock = await rpc('login_lock_status', { p_identifier: key });
  if (lock?.locked) {
    fail('Terlalu banyak percobaan. Coba lagi dalam ' + lock.minutesLeft + ' menit.', 'locked');
  }

  const email = await rpc('login_email_for', { p_identifier: key });
  if (!email) {
    await rpc('register_login_failure', { p_identifier: key });
    fail('Username atau password salah.', 'invalid');
  }

  const { error } = await client().auth.signInWithPassword({ email, password });
  if (error) {
    const record = await rpc('register_login_failure', { p_identifier: key });
    if (record?.locked) {
      fail('Terlalu banyak percobaan. Akun dikunci sementara 5 menit.', 'locked');
    }
    fail('Username atau password salah.', 'invalid');
  }

  const profile = await rpc('current_profile');
  if (!profile) {
    await client().auth.signOut();
    fail('Profil pengguna tidak ditemukan.', 'invalid');
  }
  if (!profile.isActive) {
    await client().auth.signOut();
    fail('Akun tidak aktif. Hubungi admin.', 'inactive');
  }

  await rpc('clear_login_failures', { p_identifier: key });
  await rpc('touch_login');

  const session = {
    userId: profile.id,
    staffCode: profile.staffCode,
    nama: profile.nama,
    username: profile.username,
    role: profile.role,
    lastActivityAt: Date.now(),
    expiresAt: Date.now() + SESSION_MINUTES * 60000,
  };
  writeMirror(session);
  await logActivity({ action: 'auth.login', entity: 'user', entityId: profile.id, summary: profile.nama + ' (' + profile.role + ')' }, session);
  return session;
}

export async function logout() {
  localStorage.removeItem(SESSION_KEY);
  pendingApproval = null;
  await client().auth.signOut().catch(() => {});
}

export async function verifyAdminApproval({ identifier, password }) {
  const approval = await rpc('verify_admin_approval', {
    p_identifier: String(identifier || '').trim(),
    p_password: password,
  });
  pendingApproval = approval?.token || null;
  return { ok: true, name: approval?.name || '', token: approval?.token || null };
}

/* ---------- log aktivitas ---------- */
/* Tabel log belum ada di skema (SRS menunda fitur ini). Pemanggilan tetap
   diterima agar komponen tidak berubah, tetapi tidak menulis ke mana pun. */
export async function logActivity() {}

export async function listActivity() {
  return [];
}

/* ---------- produk dan kategori ---------- */

export async function listProducts() {
  const rows = await selectTable('products', '*', { column: 'name' });
  return rows.map(productFromRow);
}

export async function listCategories() {
  const rows = await selectTable('categories', '*', { column: 'name' });
  return rows.map((row) => ({ id: row.id, name: row.name, createdAt: row.created_at }));
}

const productRow = (payload) => ({
  code: String(payload.code || '').trim(),
  barcode: payload.barcode || String(payload.code || '').replace(/^SKU-/i, ''),
  name: String(payload.name || '').trim(),
  category_id: payload.categoryId,
  purchase_price: Number(payload.purchasePrice) || 0,
  sale_price: Number(payload.salePrice) || 0,
  stock: Number(payload.stock) || 0,
  min_stock: Number(payload.minStock) || 0,
  unit: payload.unit || 'pcs',
  is_active: payload.isActive !== false,
  emoji: payload.emoji || '📦',
  image: payload.image || null,
});

export async function saveProduct(payload) {
  const row = productRow(payload);
  if (!row.code || !row.name || !row.category_id) {
    fail('Periksa kolom wajib: kode, nama, dan kategori.', 'invalid');
  }
  const id = payload.id || 'product-' + Date.now();
  const { data, error } = await client()
    .from('products')
    .upsert({ id, ...row }, { onConflict: 'id' })
    .select()
    .single();
  if (error) {
    const wrapped = new Error(
      /duplicate key/i.test(error.message)
        ? 'Kode barang sudah digunakan.'
        : error.message,
    );
    wrapped.code = /duplicate key/i.test(error.message) ? 'duplicate' : (error.code || 'save');
    throw wrapped;
  }
  return productFromRow(data);
}

export async function toggleProduct({ id, isActive }) {
  const { data, error } = await client()
    .from('products')
    .update({ is_active: Boolean(isActive) })
    .eq('id', id)
    .select()
    .single();
  if (error) fail(error.message, error.code || 'toggle');
  return productFromRow(data);
}

export async function deleteProduct({ id }) {
  const { error } = await client().from('products').delete().eq('id', id);
  if (error) {
    fail(
      /foreign key/i.test(error.message)
        ? 'Produk sudah dipakai pada transaksi atau kartu stok, jadi tidak bisa dihapus permanen. Nonaktifkan saja.'
        : error.message,
      'delete',
    );
  }
  return { id };
}

const slugify = (text) => String(text || '')
  .trim()
  .toLowerCase()
  .replace(/[^a-z0-9]+/g, '-')
  .replace(/^-+|-+$/g, '') || 'kategori-' + Date.now();

export async function saveCategory({ id, name }) {
  const clean = String(name || '').trim();
  if (!clean) fail('Nama kategori wajib diisi.', 'name');
  const row = { id: id || slugify(clean), name: clean };
  const { data, error } = await client()
    .from('categories')
    .upsert(row, { onConflict: 'id' })
    .select()
    .single();
  if (error) {
    fail(/duplicate key/i.test(error.message) ? 'Nama kategori sudah digunakan.' : error.message, 'duplicate');
  }
  return { id: data.id, name: data.name };
}

export async function deleteCategory({ id }) {
  const { error } = await client().from('categories').delete().eq('id', id);
  if (error) {
    fail(
      /foreign key/i.test(error.message)
        ? 'Kategori masih dipakai produk sehingga tidak dapat dihapus.'
        : error.message,
      'delete',
    );
  }
  return { id };
}

/* ---------- stok ---------- */

export async function listStockMovements() {
  const rows = await selectTable(
    'stock_movements',
    '*, products(name, code)',
    { column: 'created_at', ascending: false },
  );
  return rows.map((row) => ({
    id: row.id,
    productId: row.product_id,
    productName: row.products?.name || '',
    productCode: row.products?.code || '',
    type: row.type,
    quantity: row.quantity,
    stockBefore: row.stock_before,
    stockAfter: row.stock_after,
    reason: row.reason,
    userId: row.user_id,
    userName: row.user_name,
    createdAt: row.created_at,
  }));
}

export async function adjustStock(payload) {
  const result = await rpc('adjust_stock', {
    p_payload: {
      productId: payload.productId,
      action: payload.action,
      amount: payload.amount,
      reason: payload.reason,
      note: payload.note || '',
      expectedStock: payload.expectedStock ?? null,
    },
  });
  return result;
}

/* ---------- transaksi ---------- */

export async function listTransactions() {
  const rows = await selectTable(
    'transactions',
    '*, transaction_items(*)',
    { column: 'created_at', ascending: false },
  );
  return rows.map(transactionFromRow);
}

export async function getTransaction(id) {
  const { data, error } = await client()
    .from('transactions')
    .select('*, transaction_items(*)')
    .eq('id', id)
    .maybeSingle();
  if (error) fail(error.message, error.code || 'query');
  return data ? transactionFromRow(data) : null;
}

/* Pratinjau nomor berikutnya. Nomor final tetap dibuat server saat checkout,
   jadi pratinjau ini bisa berbeda bila ada kasir lain menyimpan lebih dulu. */
export async function nextTransactionId() {
  const prefix = 'TRX-' + todayKey().replace(/-/g, '') + '-';
  const { data } = await client()
    .from('transaction_counters')
    .select('last_number')
    .eq('day', todayKey())
    .maybeSingle();
  const next = (data?.last_number || 0) + 1;
  return prefix + String(next).padStart(4, '0');
}

export async function commitSale(payload, session) {
  const totals = payload.totals || {};
  const token = pendingApproval;
  pendingApproval = null;

  const transaction = await rpc('checkout', {
    p_payload: {
      items: (payload.items || []).map((item) => ({
        productId: item.productId,
        name: item.name,
        sku: item.sku,
        unit: item.unit,
        price: item.price,
        quantity: item.quantity,
        discountType: item.discountType || null,
        discountValue: item.discountValue || 0,
      })),
      paymentMethod: payload.paymentMethod,
      received: payload.received,
      discountType: totals.discountType || null,
      discountValue: totals.discountValue || 0,
      approvalToken: token,
    },
  });

  await logActivity({
    action: 'sale.create',
    entity: 'transaction',
    entityId: transaction.id,
    summary: (transaction.items?.length || 0) + ' item · ' + transaction.paymentMethod + ' · total ' + transaction.total,
  }, session);

  return {
    ...transaction,
    totalDiscount: transaction.itemDiscount + transaction.discount,
  };
}

export async function voidTransaction({ id, reason }, session) {
  const result = await rpc('void_transaction', { p_id: id, p_reason: reason });
  await logActivity({ action: 'sale.void', entity: 'transaction', entityId: id, summary: reason }, session);
  return result;
}

/* ---------- pengguna ---------- */

export async function listUsers() {
  const rows = await selectTable('profiles', '*', { column: 'staff_code' });
  return rows.map(userFromRow);
}

export async function saveUser(payload, session) {
  if (!payload.id) {
    /* Pembuatan akun Auth memerlukan service_role, jadi lewat Edge Function. */
    const { data, error } = await client().functions.invoke('admin-create-user', {
      body: {
        nama: payload.nama,
        username: payload.username,
        email: payload.email,
        role: payload.role,
        password: payload.password,
        isActive: payload.isActive !== false,
      },
    });
    if (error) {
      fail(
        /Failed to send|not found|404/i.test(error.message)
          ? 'Edge Function admin-create-user belum di-deploy. Jalankan: supabase functions deploy admin-create-user'
          : (data?.error || error.message),
        data?.code || 'edge-function',
      );
    }
    if (data?.error) fail(data.error, data.code || 'edge-function');
    await logActivity({ action: 'user.create', entity: 'user', entityId: data.user.id, summary: data.user.nama }, session);
    return data.user;
  }
  const row = {
    nama: String(payload.nama || '').trim(),
    contact: payload.email || null,
    role: payload.role === 'admin' ? 'admin' : 'kasir',
    is_active: payload.isActive !== false,
    photo: payload.photo || null,
  };
  if (!row.nama) fail('Nama wajib diisi.', 'nama');

  const { data, error } = await client()
    .from('profiles')
    .update(row)
    .eq('id', payload.id)
    .select()
    .single();
  if (error) fail(error.message, error.code || 'save');
  await logActivity({ action: 'user.save', entity: 'user', entityId: payload.id, summary: data.nama }, session);
  return userFromRow(data);
}

export async function toggleUser({ id, isActive }, session) {
  const { data, error } = await client()
    .from('profiles')
    .update({ is_active: Boolean(isActive) })
    .eq('id', id)
    .select()
    .single();
  if (error) {
    fail(
      error.details === 'forbidden'
        ? 'Anda tidak dapat menonaktifkan akun sendiri.'
        : error.message,
      error.details || error.code || 'toggle',
    );
  }
  await logActivity({ action: 'user.toggle', entity: 'user', entityId: id, summary: data.nama }, session);
  return userFromRow(data);
}

export async function resetUserPassword({ id, password }) {
  const { data, error } = await client().functions.invoke('admin-reset-password', {
    body: { id, password },
  });
  if (error) {
    fail(
      /Failed to send|not found|404/i.test(error.message)
        ? 'Edge Function admin-reset-password belum di-deploy. Jalankan: supabase functions deploy admin-reset-password'
        : (data?.error || error.message),
      data?.code || 'edge-function',
    );
  }
  if (data?.error) fail(data.error, data.code || 'edge-function');
  return { ok: true, id };
}

/* ---------- profil sendiri ---------- */

export async function getMyProfile() {
  const profile = await rpc('current_profile');
  return profile || null;
}

export async function updateProfile({ nama, email, photo }) {
  const result = await rpc('update_profile', {
    p_nama: nama,
    p_contact: email || null,
    p_photo: photo || null,
  });
  const session = readMirror();
  if (session) writeMirror({ ...session, nama: result.nama });
  return { ...result, email: result.email };
}

export async function changePassword({ currentPassword, newPassword }) {
  const profile = await rpc('current_profile');
  if (!profile) fail('Sesi tidak ditemukan.', 'unauthorized');
  if (String(newPassword || '').length < 8) fail('Password minimal 8 karakter.', 'password');

  const { error: verifyError } = await client().auth.signInWithPassword({
    email: profile.email,
    password: currentPassword,
  });
  if (verifyError) fail('Password lama salah.', 'invalid');

  const { error } = await client().auth.updateUser({ password: newPassword });
  if (error) fail(error.message, 'password');
  return { ok: true };
}

/* ---------- pengaturan ---------- */

export async function getSettings() {
  const { data, error } = await client()
    .from('settings')
    .select('value')
    .eq('key', 'store')
    .maybeSingle();
  if (error) fail(error.message, error.code || 'query');
  return settingsFromRow(data);
}

export async function saveSettings(settings) {
  const next = {
    ...DEFAULT_SETTINGS,
    ...settings,
    storeName: String(settings.storeName || '').trim(),
    vatRate: Number(settings.vatRate) || 0,
    roundTo100: Boolean(settings.roundTo100),
    defaultMinStock: Number(settings.defaultMinStock) || 0,
  };
  if (!next.storeName) fail('Nama toko wajib diisi.', 'storeName');
  if (!next.paymentMethods?.length) fail('Pilih setidaknya satu metode pembayaran.', 'payment');

  const { error } = await client()
    .from('settings')
    .upsert({ key: 'store', value: next }, { onConflict: 'key' });
  if (error) fail(error.message, error.code || 'save');
  return next;
}

/* Konfigurasi backend yang belum lengkap harus terlihat jelas, bukan gagal
   diam-diam saat halaman pertama dibuka. */
export const backendReady = hasSupabaseConfig;
