import json, pathlib

PRE = (
 "const S=ms=>new Promise(r=>setTimeout(r,ms));"
 "const $=s=>document.querySelector(s);"
 "const $$=s=>[...document.querySelectorAll(s)];"
 "const setV=(el,v)=>{const d=Object.getOwnPropertyDescriptor(el.constructor.prototype,'value');"
 "d.set.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));};"
 "const btn=(t,scope)=>[...((scope||document).querySelectorAll('button'))].find(b=>b.textContent.replace(/\\s+/g,' ').trim().includes(t));"
 "const byLabel=(t,sel)=>{const l=$$('label').find(x=>{const s=x.querySelector('span');return s&&s.textContent.trim()===t;});return l?l.querySelector(sel||'input'):null;};"
 "const dlg=t=>$$('[role=dialog]').find(d=>d.getAttribute('aria-label')===t);"
 "const toast=()=>{const t=$('[role=status]');return t?t.innerText.replace(/\\s+/g,' ').trim():'';};"
 "const ls=k=>JSON.parse(localStorage.getItem(k)||'[]');"
 "const stockOf=id=>{const p=ls('kasir_products').find(x=>x.id===id);return p?p.stock:null;};"
 "const addByCode=async(c)=>{const q=$('input[placeholder^=\"Scan barcode\"]');if(!q)return false;setV(q,c);await S(600);"
 "const row=$$('ul li button').find(b=>b.textContent.includes(c.replace(/^SKU-/,'')));if(!row)return false;row.click();await S(700);return true;};"
 "const waitFor=async(fn,ms)=>{const t=Date.now();while(Date.now()-t<(ms||6000)){try{if(fn())return true;}catch(e){}await S(150);}return false;};"
 "const login=async(u,p)=>{const ui=$('input[name=identifier]');if(!ui)return 'no-form';setV(ui,u);"
 "setV($('input[name=password]'),p);await S(250);const b=btn('Masuk');if(!b)return 'no-button';b.click();"
 "await waitFor(()=>location.hash!=='#/login',6000);await S(500);return location.hash;};"
)

def wrap(body):
    return "(async()=>{%s\n%s})()" % (PRE, body)

steps = []
parts = []
def flush():
    parts.append(list(steps))
    steps.clear()
seq = [0]
def goto(hash_, settle=2500):
    seq[0] += 1
    steps.append({"op": "goto", "url": "http://127.0.0.1:8125/?r=%d%s" % (seq[0], hash_), "settle": settle})
def ev(label, js, timeout=30000):
    steps.append({"op": "eval", "label": label, "js": js, "timeout": timeout})

def reset_session():
    ev("reset-sesi", "localStorage.removeItem('kasir_session'); 'ok'")

def login_as(user, pw, expect_hash):
    reset_session()
    goto("#/login", 2200)
    ev("login " + user, wrap("""
const landed = await login('%s','%s');
return JSON.stringify({pass: landed==='%s', detail:{landed}});
""" % (user, pw, expect_hash)))

# ---------- setup ----------
goto("#/login", 2000)
ev("setup-clear", "localStorage.clear(); 'cleared'")
goto("#/login", 2500)

# ---------- TC-01a ----------
ev("TC-01a login", wrap("""
const bad = await login('admin','salah');
const att = JSON.parse(localStorage.getItem('kasir_login_attempts')||'{}');
const good = await login('admin','admin123');
const sess = JSON.parse(localStorage.getItem('kasir_session')||'null');
const adminUser = ls('kasir_users').find(u=>u.username==='admin')||{};
return JSON.stringify({tc:'TC-01a', pass: bad==='#/login' && !!att.admin && good==='#/dashboard' && sess && sess.staffCode==='ADM-0101' && !!adminUser.lastLoginAt,
 detail:{badLanded:bad, attemptLogged:!!att.admin, goodLanded:good, session:sess&&sess.staffCode, lastLogin:!!adminUser.lastLoginAt}});
"""))

# ---------- TC-01b + login kasir ----------
reset_session()
goto("#/login", 2200)
ev("TC-01b akun nonaktif", wrap("""
const users = ls('kasir_users');
users.find(u=>u.username==='kasir').isActive = false;
localStorage.setItem('kasir_users', JSON.stringify(users));
const blocked = await login('kasir','kasir123');
const body = document.body.innerText.replace(/\\s+/g,' ');
const errText = (body.match(/[^.]*(nonaktif|tidak aktif)[^.]*/i)||[''])[0].slice(0,90);
const u2 = ls('kasir_users');
u2.find(u=>u.username==='kasir').isActive = true;
localStorage.setItem('kasir_users', JSON.stringify(u2));
localStorage.removeItem('kasir_session');
await S(500);
const good = await login('kasir','kasir123');
const sess = JSON.parse(localStorage.getItem('kasir_session')||'null');
return JSON.stringify({tc:'TC-01b', pass: blocked==='#/login' && good==='#/kasir' && sess && sess.role==='kasir',
 detail:{blockedLanded:blocked, goodLanded:good, role:sess&&sess.role, errorText:errText}});
"""))

# ---------- TC-02 redirects ----------
for h in ["#/laporan", "#/pengguna", "#/pengaturan"]:
    goto(h, 2500)
    ev("TC-02 redirect " + h, "JSON.stringify({tc:'TC-02', page:'%s', pass: location.hash.indexOf('#/kasir')===0, detail:{landed: location.hash}})" % h)

# ---------- TC-04, TC-07, TC-06, TC-05/08, TC-09, TC-12, FR-14 (kasir) ----------
goto("#/kasir", 3000)
ev("TC-04 tambah via barcode + qty", wrap("""
const okAdd = await addByCode('89912345');
const b1 = document.body.innerText.replace(/\\s+/g,' ');
const sub0 = (b1.match(/Subtotal Rp ([\\d.]+)/)||[])[1] || '';
for (let i=0;i<3;i++){ const b = document.querySelector('button[aria-label^="Tambah Indomie"]'); if(b) b.click(); await S(250); }
const b4 = document.body.innerText.replace(/\\s+/g,' ');
const sub4 = (b4.match(/Subtotal Rp ([\\d.]+)/)||[])[1] || '';
const qty = (document.querySelector('[aria-label="Jumlah"]')||{}).textContent || '';
return JSON.stringify({tc:'TC-04', pass: okAdd && sub0==='3.000' && sub4==='12.000' && qty.trim()==='4',
 detail:{added:okAdd, subtotal1:sub0, subtotal4:sub4, qty:qty.trim()}});
"""))

goto("#/kasir", 3000)
ev("TC-07 qty melebihi stok", wrap("""
const okAdd = await addByCode('89954321');
for (let i=0;i<9;i++){ const b = document.querySelector('button[aria-label^="Tambah Aqua"]'); if(b) b.click(); await S(250); }
const qty = (document.querySelector('[aria-label="Jumlah"]')||{}).textContent || '';
const b = document.body.innerText.replace(/\\s+/g,' ');
const sub = (b.match(/Subtotal Rp ([\\d.]+)/)||[])[1] || '';
return JSON.stringify({tc:'TC-07', pass: okAdd && qty.trim()==='8' && sub==='32.000',
 detail:{added:okAdd, qty:qty.trim(), subtotal:sub, stockAqua:stockOf('aqua')}});
"""))

ev("TC-06 bayar kurang", wrap("""
const before = ls('kasir_transactions').length;
setV($('input[placeholder="0"]'),'20000'); await S(400);
btn('Proses pembayaran').click(); await S(800);
const d = dlg('Konfirmasi pembayaran');
const opened = !!d;
const simpan = d ? [...d.querySelectorAll('button')].find(b=>/Bayar/.test(b.textContent)) : null;
if (simpan) { simpan.click(); await S(1600); }
const msg = d?.querySelector('[role=status]')?.innerText || '';
const stillOpen = !!dlg('Konfirmasi pembayaran');
const count = ls('kasir_transactions').length;
if (stillOpen) { btn('Kembali',d).click(); await S(400); }
return JSON.stringify({tc:'TC-06', pass: opened && stillOpen && simpan?.disabled && /kurang/i.test(msg) && count===before && !dlg('Konfirmasi pembayaran'),
 detail:{dialogOpened:opened, toast:msg, transactions:count, dialogStayedOpen:stillOpen}});
"""))

goto("#/kasir", 3000)
ev("TC-05/08 simpan transaksi", wrap("""
const before = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
await addByCode('88822222'); await addByCode('89987654'); await addByCode('89954321');
const b = document.body.innerText.replace(/\\s+/g,' ');
const sub = (b.match(/Subtotal Rp ([\\d.]+)/)||[])[1] || '';
const total = (b.match(/Total bayar Rp ([\\d.]+)/)||[])[1] || '';
setV($('input[placeholder="0"]'),'20000'); await S(400);
const change = (document.body.innerText.replace(/\\s+/g,' ').match(/Kembalian Rp ([\\d.]+)/)||[])[1] || '';
btn('Proses pembayaran').click(); await S(800);
const d = dlg('Konfirmasi pembayaran');
const dialogTotal = d ? (d.innerText.replace(/\\s+/g,' ').match(/Total tagihan Rp ([\\d.]+)/)||[])[1] : '';
const simpan = d ? [...d.querySelectorAll('button')].find(b=>/Bayar/.test(b.textContent)) : null;
if (simpan) simpan.click();
await S(2600);
const rc = dlg('Transaksi berhasil');
const rtext = rc ? rc.innerText.replace(/\\s+/g,' ') : '';
const list = ls('kasir_transactions');
const tx = list[0]||{};
const after = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
return JSON.stringify({tc:'TC-05', pass: sub==='15.500' && total==='15.500' && dialogTotal==='15.500' && change==='4.500' && !!rc && rtext.includes('15.500') && list.length===1 && (tx.items||[]).length===3 && tx.status==='selesai' && Number(tx.total)===15500,
 tc08:{pass: after.aqua===before.aqua-1 && after.bread===before.bread-1 && after.chitato===before.chitato-1, before, after},
 detail:{subtotal:sub, total, dialogTotal, change, receiptOpen:!!rc, txId:tx.id, items:(tx.items||[]).map(i=>i.productId+'x'+i.quantity), totalValue:tx.total, status:tx.status, receiptText:rtext.slice(0,160)}});
"""))

goto("#/riwayat", 3200)
ev("TC-09 cari riwayat", wrap("""
const tx = ls('kasir_transactions')[0]||{};
const input = $('input[placeholder^="Cari nomor transaksi"]');
setV(input, tx.id); await S(1000);
const rows = $$('tbody tr');
const found = rows.some(r=>r.innerText.includes(tx.id));
const rowText = rows.length ? rows[0].innerText.replace(/\\s+/g,' ') : '';
const detailBtn = rows.length ? [...rows[0].querySelectorAll('button')].find(b=>b.textContent.trim()==='Detail') : null;
if (detailBtn) { detailBtn.click(); await S(1000); }
const d = dlg(tx.id);
const text = d ? d.innerText.replace(/\\s+/g,' ') : '';
if (d) { const c = [...d.querySelectorAll('button')].find(b=>b.textContent.trim()==='Tutup'); if (c) c.click(); await S(300); }
return JSON.stringify({tc:'TC-09', pass: found && rows.length===1 && !!d && /Selesai/.test(rowText) && text.includes(tx.id) && /Total/.test(text),
 detail:{search:tx.id, rows:rows.length, found, dialogOpen:!!d, rowText:rowText.slice(0,80), detailSnippet:text.slice(0,100)}});
"""))

goto("#/kasir", 3000)
ev("TC-12 rollback gagal simpan", wrap("""
const beforeData = ['kasir_products','kasir_stock_movements','kasir_transactions'].map(k=>[k,localStorage.getItem(k)]);
const beforeTx = ls('kasir_transactions').length;
const beforeStock = stockOf('indomie');
const orig = Storage.prototype.setItem;
let tripped = false;
Storage.prototype.setItem = function(k,v){ if(!tripped && k==='kasir_transactions'){ tripped = true; throw new Error('simulasi penyimpanan gagal'); } return orig.call(this,k,v); };
await addByCode('89912345'); await S(400);
setV($('input[placeholder="0"]'),'5000'); await S(400);
btn('Proses pembayaran').click(); await S(800);
const d = dlg('Konfirmasi pembayaran');
const simpan = d ? [...d.querySelectorAll('button')].find(b=>/Bayar/.test(b.textContent)) : null;
if (simpan) simpan.click();
await S(2400);
Storage.prototype.setItem = orig;
const restored = beforeData.every(([k,v])=>localStorage.getItem(k)===v);
const error = d?.querySelector('[role=alert]')?.innerText || '';
const afterStock = stockOf('indomie');
const afterTx = ls('kasir_transactions').length;
return JSON.stringify({tc:'TC-12', pass: tripped && restored && !!error && afterStock===beforeStock && afterTx===beforeTx,
 detail:{tripped, restored, beforeStock, afterStock, beforeTx, afterTx, error}});
"""))

ev("FR-14a diskon 20% perlu Admin", wrap("""
const payment = dlg('Konfirmasi pembayaran');
if (payment) { btn('Kembali', payment).click(); await S(400); }
const cancel = btn('Batal (F9)');
if (cancel && !cancel.disabled) {
  cancel.click(); await S(600);
  btn('Batalkan transaksi', dlg('Batalkan transaksi?')).click(); await S(500);
}
await addByCode('87123456');
const discBtn = btn('Tambah diskon item');
const opened = !!discBtn;
if (discBtn) { discBtn.click(); await S(900); }
const d = dlg('Diskon item');
const typeSel = d ? d.querySelector('select') : null;
const valInput = d ? d.querySelector('input[type=number]') : null;
if (typeSel) { typeSel.value='percent'; typeSel.dispatchEvent(new Event('change',{bubbles:true})); }
if (valInput) setV(valInput,'20');
await S(800);
const totalAfter = d ? (d.innerText.replace(/\\s+/g,' ').match(/Total setelah diskon Rp ([\\d.]+)/)||[])[1] : '';
const pwdFields = d ? [...d.querySelectorAll('input')].filter(i=>i.type==='password').length : 0;
const b = document.body.innerText.replace(/\\s+/g,' ');
const subtotal = (b.match(/Subtotal Rp ([\\d.]+)/)||[])[1] || '';
return JSON.stringify({tc:'FR-14a', pass: opened && !!d && pwdFields>0 && totalAfter==='400',
 detail:{opened, dialogOpen:!!d, passwordFields:pwdFields, totalAfterDiscount:totalAfter, subtotal}});
"""))

ev("FR-14b diskon dengan Admin", wrap("""
const d = dlg('Diskon item');
const pwd = d.querySelector('input[type=password]');
const userField = [...d.querySelectorAll('input')].find(i=>i.type!=='password' && i.type!=='number' && (i.placeholder||'')==='admin');
if (userField) setV(userField,'admin');
setV(pwd,'admin123');
await S(400);
const apply = [...d.querySelectorAll('button')].find(b=>b.textContent.trim()==='Terapkan');
if (apply) apply.click();
await S(2000);
const b = document.body.innerText.replace(/\\s+/g,' ');
const total = (b.match(/Total bayar Rp ([\\d.]+)/)||[])[1] || '';
const closed = !dlg('Diskon item');
return JSON.stringify({tc:'FR-14b', pass: closed && total==='400', detail:{dialogClosed:closed, total, toast:toast()}});
"""))

# ---------- admin block ----------
flush()
login_as("admin", "admin123", "#/dashboard")

goto("#/produk", 3200)
ev("TC-03 kode duplikat", wrap("""
const before = ls('kasir_products').length;
const add = btn('Tambah produk');
const opened = !!add;
if (add) { add.click(); await S(1000); }
const code = byLabel('Kode barang');
if (code) setV(code,'SKU-89912345');
const name = byLabel('Nama produk'); if (name) setV(name,'Uji Duplikat');
const cat = byLabel('Kategori','select');
if (cat && cat.options.length>1) { cat.value = cat.options[1].value; cat.dispatchEvent(new Event('change',{bubbles:true})); }
const purchase = byLabel('Harga beli'); if (purchase) setV(purchase,'1000');
const sale = byLabel('Harga jual'); if (sale) setV(sale,'1500');
const stock = byLabel('Stok'); if (stock) setV(stock,'5');
const min = byLabel('Stok minimum'); if (min) setV(min,'1');
await S(500);
const submit = btn('Simpan produk');
if (submit) submit.click();
await S(1800);
const after = ls('kasir_products').length;
return JSON.stringify({tc:'TC-03', pass: opened && !!code && /sudah digunakan/i.test(toast()) && after===before,
 detail:{opened, hasCodeField:!!code, toast:toast(), before, after}});
"""))

goto("#/laporan", 3800)
ev("TC-10 laporan periode", wrap("""
const txt = (document.body.innerText||'').replace(/\\s+/g,' ');
return JSON.stringify({tc:'TC-10', pass: txt.includes('15.500') && /omzet/i.test(txt), detail:{hasTotal:txt.includes('15.500'), snippet:txt.slice(0,200)}});
"""))
ev("FR-18 ekspor CSV", wrap("""
let captured = null;
const origCreate = URL.createObjectURL;
URL.createObjectURL = function(blob){ captured = {type: blob.type, size: blob.size}; return origCreate.call(URL, blob); };
const b = btn('Ekspor CSV');
if (b) b.click();
await S(1800);
URL.createObjectURL = origCreate;
return JSON.stringify({tc:'FR-18', pass: !!captured && /csv/i.test(captured.type) && captured.size>100, detail:{captured, button:!!b}});
"""))

goto("#/riwayat", 3200)
ev("TC-11 void transaksi", wrap("""
const tx = ls('kasir_transactions')[0]||{};
const before = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
const rows = $$('tbody tr');
const detailBtn = rows.length ? [...rows[0].querySelectorAll('button')].find(b=>b.textContent.trim()==='Detail') : null;
if (detailBtn) { detailBtn.click(); await S(1000); }
const d = dlg(tx.id);
const voidBtn = d ? [...d.querySelectorAll('button')].find(b=>/Void transaksi/i.test(b.textContent)) : null;
const canStart = !!voidBtn;
if (voidBtn) { voidBtn.click(); await S(900); }
const vd = dlg('Void transaksi');
const ta = vd ? vd.querySelector('textarea') : null;
if (ta) setV(ta,'Uji regresi pembatalan');
await S(400);
const submit = vd ? [...vd.querySelectorAll('button')].find(b=>/Ya, batalkan/i.test(b.textContent)) : null;
if (submit) submit.click();
await S(2600);
const vtx = (ls('kasir_transactions').find(t=>t.id===tx.id))||{};
const after = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
return JSON.stringify({tc:'TC-11', pass: canStart && vtx.status==='dibatalkan' && vtx.voidReason==='Uji regresi pembatalan' && after.aqua===before.aqua+1 && after.bread===before.bread+1 && after.chitato===before.chitato+1,
 detail:{canStart, status:vtx.status, reason:vtx.voidReason, before, after, toast:toast(), uiShowsVoid:/Dibatalkan/.test(document.body.innerText)}});
"""))

goto("#/laporan", 3800)
ev("TC-10b laporan tanpa void", wrap("""
const txt = (document.body.innerText||'').replace(/\\s+/g,' ');
return JSON.stringify({tc:'TC-10b', pass: !txt.includes('15.500'), detail:{stillShows15500: txt.includes('15.500'), snippet:txt.slice(0,160)}});
"""))

goto("#/pengguna", 3400)
ev("FR-09 proteksi admin sendiri", wrap("""
const rows = $$('tbody tr');
const adminRow = rows.find(r=>r.innerText.includes('ADM-0101'));
const buttons = adminRow ? [...adminRow.querySelectorAll('button')] : [];
const selfToggle = buttons.find(b=>/Nonaktifkan/i.test(b.textContent));
const otherRow = rows.find(r=>r.innerText.includes('KSR-0881'));
const otherToggle = otherRow ? [...otherRow.querySelectorAll('button')].find(b=>/Nonaktifkan/i.test(b.textContent)) : null;
const adminStillActive = (ls('kasir_users').find(u=>u.username==='admin')||{}).isActive === true;
const pass = rows.length>=2 && !!selfToggle && selfToggle.disabled === true && /Tidak dapat menonaktifkan akun sendiri/i.test(selfToggle.title||'') && !!otherToggle && otherToggle.disabled === false && adminStillActive;
return JSON.stringify({tc:'FR-09', pass, detail:{rows:rows.length, selfDisabled:selfToggle&&selfToggle.disabled, selfTitle:selfToggle&&selfToggle.title, otherDisabled:otherToggle&&otherToggle.disabled, adminStillActive}});
"""))

goto("#/stok", 3400)
ev("FR-10 alasan wajib", wrap("""
const adj = btn('Sesuaikan');
if (!adj) return JSON.stringify({tc:'FR-10', pass:false, detail:{reason:'no button'}});
adj.click(); await S(1000);
const d = $$('[role=dialog]').find(x=>/Sesuaikan stok/i.test(x.getAttribute('aria-label')||''));
if (!d) return JSON.stringify({tc:'FR-10', pass:false, detail:{reason:'no dialog'}});
const selects = [...d.querySelectorAll('select')];
const reasonSel = selects[1] || selects[0];
const amount = d.querySelector('input[type=number]');
const productName = (d.getAttribute('aria-label')||'').split('·').pop().trim();
const pid = (ls('kasir_products').find(p=>productName.includes(p.name))||{}).id;
const stockBefore = pid ? stockOf(pid) : null;
reasonSel.value=''; reasonSel.dispatchEvent(new Event('change',{bubbles:true}));
setV(amount,'5'); await S(500);
const save = [...d.querySelectorAll('button')].find(b=>/Simpan penyesuaian/.test(b.textContent));
save.click(); await S(1500);
const text = d.innerText.replace(/\\s+/g,' ');
const blocked = /wajib dipilih/i.test(text);
const stockAfterBlocked = pid ? stockOf(pid) : null;
reasonSel.value = reasonSel.options.length ? reasonSel.options[0].value : 'Koreksi';
reasonSel.dispatchEvent(new Event('change',{bubbles:true}));
await S(500);
save.click(); await S(2200);
const stockAfter = pid ? stockOf(pid) : null;
return JSON.stringify({tc:'FR-10', pass: blocked && stockAfterBlocked===stockBefore && stockAfter===stockBefore+5,
 detail:{product:pid, blockedWithoutReason:blocked, stockBefore, stockAfterBlocked, stockAfter, text:text.slice(0,140)}});
"""))

goto("#/pengaturan", 3400)
ev("FR-11 pengaturan tersimpan", wrap("""
const nameInput = $$('input').find(i=>i.value && i.value.toLowerCase().includes('brahamart')) || $$('input')[0];
const before = nameInput ? nameInput.value : '';
if (nameInput) { setV(nameInput, before + ' X'); await S(500); }
const save = btn('Simpan');
if (save) { save.click(); await S(1800); }
const persisted = (localStorage.getItem('kasir_settings')||'').includes('X');
if (nameInput && before) { setV(nameInput, before); await S(400); if (save) { save.click(); await S(1500); } }
return JSON.stringify({tc:'FR-11', pass: !!nameInput && persisted, detail:{field:nameInput&&nameInput.value, persisted, toast:toast()}});
"""))

goto("#/riwayat", 3400)
ev("FR-16 cetak ulang struk", wrap("""
const rows = $$('tbody tr');
const detailBtn = rows.length ? [...rows[0].querySelectorAll('button')].find(b=>b.textContent.trim()==='Detail') : null;
if (detailBtn) { detailBtn.click(); await S(1200); }
const areas = $$('.print-area');
const txt = areas.length ? areas[0].innerText.replace(/\\s+/g,' ') : '';
const reprint = $$('[role=dialog] button').find(b=>/Cetak ulang/i.test(b.textContent));
let cssPrint = false;
for (const s of document.styleSheets){ try { cssPrint = cssPrint || [...s.cssRules].some(r=>r.cssText && r.cssText.includes('print-area')); } catch(e){} }
const d = $$('[role=dialog]')[0];
if (d) { const c = [...d.querySelectorAll('button')].find(b=>b.textContent.trim()==='Tutup'); if (c) c.click(); await S(300); }
return JSON.stringify({tc:'FR-16', pass: areas.length>0 && txt.length>20 && !!reprint && cssPrint, detail:{printAreas:areas.length, hasReprintButton:!!reprint, hasPrintCss:cssPrint, snippet:txt.slice(0,120)}});
"""))

goto("#/profil", 3200)
ev("FR-19 profil sendiri", wrap("""
const nameField = byLabel('Nama lengkap') || byLabel('Nama');
const pwdFields = $$('input').filter(i=>i.type==='password');
const hasPwdForm = !!byLabel('Password baru');
return JSON.stringify({tc:'FR-19', pass: !!nameField && (pwdFields.length>=1 || hasPwdForm), detail:{url:location.hash, hasName:!!nameField, passwordFields:pwdFields.length, hasPwdForm}});
"""))

goto("#/dashboard", 4200)
ev("NFR-01 font floor + dashboard", wrap("""
const small = $$('*').filter(e=>{ if(!e.textContent || !e.textContent.trim()) return false; const st=getComputedStyle(e); if(st.display==='none'||st.visibility==='hidden') return false; return parseFloat(st.fontSize) < 13.5; });
const chart = !!document.querySelector('svg');
const errors = window.__errs || [];
return JSON.stringify({tc:'NFR-01', pass: small.length===0 && errors.length===0 && chart, detail:{elementsUnder135:small.length, sample:small.slice(0,3).map(e=>e.tagName+'.'+(e.className||'')+' '+getComputedStyle(e).fontSize), chart, errors}});
"""))

flush()
out = pathlib.Path(__file__).with_name("lanjutan-a.json")
out.write_text(json.dumps(parts[0]), encoding="utf-8")
out2 = pathlib.Path(__file__).with_name("lanjutan-b.json")
out2.write_text(json.dumps(parts[1]), encoding="utf-8")
print("wrote part A", len(parts[0]), "steps; part B", len(parts[1]), "steps")
