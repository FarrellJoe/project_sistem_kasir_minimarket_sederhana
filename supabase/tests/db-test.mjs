/* =========================================================
   db-test.mjs — uji skema, RLS, dan RPC Brahamart POS
   ---------------------------------------------------------
   Menjalankan supabase/schema.sql → functions.sql → policies.sql → seed.sql
   pada Postgres WASM (PGlite), lalu menguji perilakunya sebagai anon,
   authenticated (admin), dan authenticated (kasir).

   Jalankan dari akar repo:
     npm i --no-save @electric-sql/pglite
     node supabase/tests/db-test.mjs

   Keluaran: baris PASS/FAIL per pemeriksaan, lalu ringkasan.
   ========================================================= */

import { PGlite } from '@electric-sql/pglite';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const SUPABASE_DIR = join(HERE, '..');
const read = (name) => readFileSync(join(SUPABASE_DIR, name), 'utf8');

const ADMIN = '11111111-1111-4111-8111-111111111111';
const KASIR = '22222222-2222-4222-8222-222222222222';

let pass = 0;
let fail = 0;
const lines = [];

function ok(name, condition, detail) {
  if (condition) {
    pass += 1;
    lines.push(`PASS  ${name}`);
  } else {
    fail += 1;
    lines.push(`FAIL  ${name}${detail ? ' — ' + detail : ''}`);
  }
}

function same(name, actual, expected) {
  ok(name, JSON.stringify(actual) === JSON.stringify(expected), `dapat ${JSON.stringify(actual)}, harusnya ${JSON.stringify(expected)}`);
}

const db = new PGlite();

/* ---------- muat berkas dalam urutan yang benar ---------- */

try {
  await db.exec(read('tests/local-bootstrap.sql'));
  await db.exec(read('schema.sql'));
  await db.exec(read('functions.sql'));
  await db.exec(read('policies.sql'));
  await db.exec(read('seed.sql'));
} catch (error) {
  console.error('GAGAL memuat SQL:', error.message);
  console.error('posisi:', error.position, 'petunjuk:', error.hint || '-');
  process.exit(2);
}

/* Supabase memberi hak tabel ke anon/authenticated secara default lalu
   membatasi lewat RLS. Tiruan yang sama di sini supaya yang diuji memang
   kebijakan RLS-nya, bukan hak tabel. */
await db.exec(`
  grant usage on schema public to anon, authenticated, service_role;
  grant all on all tables in schema public to anon, authenticated, service_role;
  grant all on all sequences in schema public to anon, authenticated, service_role;
`);

/* ---------- bantuan peran ---------- */

async function as(role, uid, fn) {
  await db.exec(`set role ${role}`);
  if (uid) {
    await db.query("select set_config('request.jwt.claim.sub', $1, false)", [uid]);
  } else {
    await db.query("select set_config('request.jwt.claim.sub', '', false)");
  }
  try {
    return await fn();
  } finally {
    await db.exec('reset role');
  }
}

const asAdmin = (fn) => as('authenticated', ADMIN, fn);
const asKasir = (fn) => as('authenticated', KASIR, fn);
const asAnon = (fn) => as('anon', null, fn);

const rows = async (sql, params) => (await db.query(sql, params)).rows;
const one = async (sql, params) => (await rows(sql, params))[0];

async function expectError(name, detailCode, fn) {
  try {
    await fn();
    ok(name, false, 'tidak melempar galat');
  } catch (error) {
    const detail = error.detail || error.details || '';
    const matched = detail === detailCode
      /* Beberapa penolakan datang dari PostgreSQL sendiri, bukan dari RPC:
         pelanggaran RLS dan hak eksekusi tidak punya detail kustom. */
      || (detailCode === 'forbidden' && /row-level security/i.test(error.message))
      || (detailCode === 'unauthorized' && /permission denied/i.test(error.message));
    ok(name, matched, `detail=${JSON.stringify(detail)} pesan=${error.message}`);
  }
}

/* =========================================================
   1. Seed dan struktur
   ========================================================= */

same('seed: 6 kategori', Number((await one('select count(*)::int as n from public.categories')).n), 6);
same('seed: 30 produk', Number((await one('select count(*)::int as n from public.products')).n), 30);
same('seed: 2 profil', Number((await one('select count(*)::int as n from public.profiles')).n), 2);
same('seed: pengaturan toko', (await one("select value->>'storeName' as n from public.settings where key='store'")).n, 'Brahamart');
same('seed: akun Auth punya hash', (await one('select count(*)::int as n from auth.users where encrypted_password is not null')).n, 2);

/* =========================================================
   2. RLS baca
   ========================================================= */

const adminProfiles = await asAdmin(() => rows('select username from public.profiles order by username'));
same('admin melihat semua profil', adminProfiles.map((r) => r.username), ['admin', 'kasir']);

const kasirProfiles = await asKasir(() => rows('select username from public.profiles'));
same('kasir hanya melihat profilnya', kasirProfiles.map((r) => r.username), ['kasir']);

const anonProfiles = await asAnon(() => rows('select * from public.profiles'));
same('anon tidak melihat profil', anonProfiles.length, 0);

const anonProducts = await asAnon(() => rows('select * from public.products'));
same('anon tidak melihat produk', anonProducts.length, 0);

const kasirProducts = await asKasir(() => rows('select id from public.products'));
same('kasir melihat 30 produk aktif', kasirProducts.length, 30);

await asAdmin(async () => {
  await db.query("update public.products set is_active = false where id = 'sugar'");
});
same('kasir tidak melihat produk nonaktif', (await asKasir(() => rows('select id from public.products'))).length, 29);
same('admin tetap melihat produk nonaktif', (await asAdmin(() => rows('select id from public.products'))).length, 30);
await asAdmin(async () => {
  await db.query("update public.products set is_active = true where id = 'sugar'");
});

await expectError('kasir tidak boleh menulis produk', 'forbidden', () =>
  asKasir(() => db.query("insert into public.products (id, code, name, category_id, purchase_price, sale_price, stock, min_stock, unit) values ('x','SKU-X','X','minuman',1,2,1,1,'pcs')")),
);

const anonSettings = await asAnon(() => rows('select * from public.settings'));
same('anon tidak melihat pengaturan', anonSettings.length, 0);
same('kasir melihat pengaturan', (await asKasir(() => rows('select * from public.settings'))).length, 1);

/* =========================================================
   3. Login: email lookup dan pembatasan percobaan
   ========================================================= */

same('login_email_for username', await asAnon(async () => (await one("select public.login_email_for('admin') as e")).e), 'admin@brahamart.test');
same('login_email_for email', await asAnon(async () => (await one("select public.login_email_for('KASIR@brahamart.test') as e")).e), 'kasir@brahamart.test');
same('login_email_for tidak dikenal', await asAnon(async () => (await one("select public.login_email_for('tidak-ada') as e")).e), null);

const lockStart = await asAnon(async () => await one("select public.login_lock_status('kasir') as s"));
same('status awal tidak terkunci', lockStart.s.locked, false);

let lastFail = null;
for (let i = 0; i < 5; i += 1) {
  lastFail = await asAnon(async () => await one("select public.register_login_failure('kasir') as s"));
}
same('5 kegagalan mengunci akun', lastFail.s.locked, true);
same('kunci 5 menit', lastFail.s.minutesLeft, 5);
const blocked = await asAnon(async () => await one("select public.login_lock_status('kasir') as s"));
same('login_lock_status membaca kunci', blocked.s.locked, true);
await asAnon(async () => { await db.query("select public.clear_login_failures('kasir')"); });
same('clear_login_failures membuka kunci', (await asAnon(async () => await one("select public.login_lock_status('kasir') as s"))).s.locked, false);

/* =========================================================
   4. Checkout: total, kembalian, stok, kartu stok
   ========================================================= */

const salePayload = {
  paymentMethod: 'Tunai',
  received: 20000,
  items: [
    { productId: 'bread', name: 'Roti Sari Roti', price: 6000, quantity: 1 },
    { productId: 'chitato', name: 'Chitato', price: 5500, quantity: 1 },
    { productId: 'aqua', name: 'Aqua', price: 4000, quantity: 1 },
  ],
};

const sale = await asKasir(async () => (await one('select public.checkout($1::jsonb) as tx', [JSON.stringify(salePayload)])).tx);

same('nomor transaksi berformat TRX-YYYYMMDD-NNNN', /^TRX-\d{8}-\d{4}$/.test(sale.id), true);
same('total Rp 15.500', Number(sale.total), 15500);
same('subtotal Rp 15.500', Number(sale.subtotal), 15500);
same('kembalian Rp 4.500', Number(sale.change), 4500);
same('PPN termasuk Rp 1.536', Number(sale.taxIncluded), 1536);
same('status selesai', sale.status, 'selesai');
same('3 baris item', sale.items.length, 3);
same('nama kasir tersimpan', sale.cashierName, 'Siti Aminah');

const stocks = await asAdmin(() => rows("select id, stock from public.products where id in ('bread','chitato','aqua') order by id"));
same('stok berkurang sesuai qty', stocks.map((r) => `${r.id}:${r.stock}`), ['aqua:7', 'bread:14', 'chitato:23']);

const moves = await asAdmin(() => rows("select type, quantity from public.stock_movements where reason = $1 order by product_id", [sale.id]));
same('3 kartu stok penjualan', moves.map((r) => `${r.type}:${r.quantity}`), ['penjualan:-1', 'penjualan:-1', 'penjualan:-1']);

const txCountBefore = Number((await asAdmin(() => one('select count(*)::int as n from public.transactions'))).n);

await expectError('stok tidak cukup ditolak', 'stock', () =>
  asKasir(() => db.query('select public.checkout($1::jsonb)', [JSON.stringify({
    paymentMethod: 'Tunai', received: 999999,
    items: [{ productId: 'aqua', price: 4000, quantity: 999 }],
  })])),
);
same('transaksi gagal tidak meninggalkan baris', Number((await asAdmin(() => one('select count(*)::int as n from public.transactions'))).n), txCountBefore);
same('stok tidak berubah setelah gagal', Number((await asAdmin(() => one("select stock from public.products where id='aqua'"))).stock), 7);

await expectError('harga berubah ditolak', 'changed', () =>
  asKasir(() => db.query('select public.checkout($1::jsonb)', [JSON.stringify({
    paymentMethod: 'Tunai', received: 999999,
    items: [{ productId: 'aqua', price: 1, quantity: 1 }],
  })])),
);

await expectError('uang kurang ditolak', 'change', () =>
  asKasir(() => db.query('select public.checkout($1::jsonb)', [JSON.stringify({
    paymentMethod: 'Tunai', received: 1000,
    items: [{ productId: 'aqua', price: 4000, quantity: 1 }],
  })])),
);

await expectError('anon tidak boleh checkout', 'unauthorized', () =>
  asAnon(() => db.query('select public.checkout($1::jsonb)', [JSON.stringify(salePayload)])),
);

/* =========================================================
   5. Diskon > 10%: persetujuan Admin (FR-14)
   ========================================================= */

const discPayload = {
  paymentMethod: 'Tunai',
  received: 1000,
  items: [{ productId: 'plastic', name: 'Kantong Plastik M', price: 500, quantity: 1, discountType: 'percent', discountValue: 20 }],
};

await expectError('diskon 20% tanpa persetujuan ditolak', 'approval', () =>
  asKasir(() => db.query('select public.checkout($1::jsonb)', [JSON.stringify(discPayload)])),
);

await expectError('kredensial Admin salah ditolak', 'invalid', () =>
  asKasir(() => db.query("select public.verify_admin_approval('admin','salah')")),
);

const approval = await asKasir(async () =>
  (await one("select public.verify_admin_approval('admin','admin123') as a")).a,
);
same('persetujuan Admin diterbitkan', approval.ok, true);
same('nama penyetuju', approval.name, 'Rina Pratama');
ok('token persetujuan berbentuk UUID', /^[0-9a-f-]{36}$/.test(String(approval.token)), String(approval.token));

const discSale = await asKasir(async () =>
  (await one('select public.checkout($1::jsonb) as tx', [JSON.stringify({ ...discPayload, approvalToken: approval.token })])).tx,
);
same('diskon 20% pada Rp 500 jadi Rp 400', Number(discSale.total), 400);
same('diskon item tercatat Rp 100', Number(discSale.items[0].discount), 100);
same('penyetuju tersimpan di item', discSale.items[0].discountApprovedBy, 'Rina Pratama');

await expectError('token yang sama tidak bisa dipakai dua kali', 'approval', () =>
  asKasir(() => db.query('select public.checkout($1::jsonb)', [JSON.stringify({ ...discPayload, approvalToken: approval.token })])),
);

/* =========================================================
   6. Void (FR-17)
   ========================================================= */

await expectError('kasir tidak boleh void', 'forbidden', () =>
  asKasir(() => db.query('select public.void_transaction($1, $2)', [sale.id, 'uji'])),
);

await expectError('void tanpa alasan ditolak', 'reason', () =>
  asAdmin(() => db.query('select public.void_transaction($1, $2)', [sale.id, '  '])),
);

const voided = await asAdmin(async () =>
  (await one('select public.void_transaction($1,$2) as v', [sale.id, 'Uji regresi pembatalan'])).v,
);
same('status transaksi dibatalkan', voided.status, 'dibatalkan');
same('alasan void tersimpan', voided.voidReason, 'Uji regresi pembatalan');
same('penyebab tercatat', voided.voidedByName, 'Rina Pratama');

const stocksAfterVoid = await asAdmin(() => rows("select id, stock from public.products where id in ('bread','chitato','aqua') order by id"));
same('stok kembali setelah void', stocksAfterVoid.map((r) => `${r.id}:${r.stock}`), ['aqua:8', 'bread:15', 'chitato:24']);

await expectError('void dua kali ditolak', 'already-void', () =>
  asAdmin(() => db.query('select public.void_transaction($1,$2)', [sale.id, 'lagi'])),
);

/* =========================================================
   7. Penyesuaian stok (FR-10)
   ========================================================= */

await expectError('penyesuaian tanpa alasan ditolak', 'reason', () =>
  asAdmin(() => db.query('select public.adjust_stock($1::jsonb)', [JSON.stringify({ productId: 'indomie', action: 'add', amount: 5 })])),
);

await expectError('kasir tidak boleh menyesuaikan stok', 'forbidden', () =>
  asKasir(() => db.query('select public.adjust_stock($1::jsonb)', [JSON.stringify({ productId: 'indomie', action: 'add', amount: 5, reason: 'Koreksi' })])),
);

const adjusted = await asAdmin(async () =>
  (await one('select public.adjust_stock($1::jsonb) as r', [JSON.stringify({ productId: 'indomie', action: 'add', amount: 5, reason: 'Koreksi / stock opname', expectedStock: 120 })])).r,
);
same('stok bertambah 5', adjusted.stockAfter, 125);
same('stok sebelum tercatat', adjusted.stockBefore, 120);

await expectError('expectedStock basi ditolak', 'stale', () =>
  asAdmin(() => db.query('select public.adjust_stock($1::jsonb)', [JSON.stringify({ productId: 'indomie', action: 'add', amount: 1, reason: 'Koreksi', expectedStock: 120 })])),
);

const movement = await asAdmin(() =>
  one("select type, quantity, stock_before, stock_after, user_name from public.stock_movements where product_id='indomie' order by id desc limit 1"),
);
same('kartu stok penyesuaian', `${movement.type}:${movement.quantity}:${movement.stock_before}->${movement.stock_after}`, 'masuk:5:120->125');

/* =========================================================
   8. Profil dan identitas (FR-19)
   ========================================================= */

const updated = await asKasir(async () =>
  (await one("select public.update_profile('Siti Aminah','0812-9999-0000',null) as p")).p,
);
same('nama profil diperbarui', updated.nama, 'Siti Aminah');
same('kontak diperbarui', updated.contact, '0812-9999-0000');

await asKasir(async () => {
  await db.query("update public.profiles set nama = 'Siti A.' where id = $1", [KASIR]);
});
same('kasir boleh mengubah namanya sendiri', (await asAdmin(() => one('select nama from public.profiles where id=$1', [KASIR]))).nama, 'Siti A.');

await expectError('kasir tidak boleh menaikkan perannya', 'forbidden', () =>
  asKasir(() => db.query("update public.profiles set role = 'admin' where id = $1", [KASIR])),
);

await expectError('kasir tidak boleh mengaktifkan akun nonaktif', 'forbidden', () =>
  asKasir(() => db.query("update public.profiles set is_active = false where id = $1", [KASIR])),
);

/* =========================================================
   9. Visibilitas transaksi per peran
   ========================================================= */

same('kasir melihat transaksinya sendiri', (await asKasir(() => rows('select id from public.transactions'))).length, 2);
same('admin melihat semua transaksi', (await asAdmin(() => rows('select id from public.transactions'))).length, 2);
same('anon tidak melihat transaksi', (await asAnon(() => rows('select * from public.transactions'))).length, 0);
same('item transaksi ikut terlihat kasir', (await asKasir(() => rows('select id from public.transaction_items'))).length, 4);

/* =========================================================
   10. Nomor transaksi berurutan
   ========================================================= */

const ids = await asKasir(async () => [
  (await one('select public.next_transaction_id() as id')).id,
  (await one('select public.next_transaction_id() as id')).id,
]);
ok('nomor transaksi naik berurutan', /-0003$/.test(ids[0]) && /-0004$/.test(ids[1]), ids.join(' / '));

/* =========================================================
   Ringkasan
   ========================================================= */

console.log(lines.join('\n'));
console.log(`\n${pass} lulus, ${fail} gagal, total ${pass + fail} pemeriksaan`);
process.exit(fail === 0 ? 0 : 1);
