import json, pathlib

PRE = ("const S=ms=>new Promise(r=>setTimeout(r,ms));"
       "const $=s=>document.querySelector(s);"
       "const $$=s=>[...document.querySelectorAll(s)];"
       "const setV=(el,v)=>{const d=Object.getOwnPropertyDescriptor(el.constructor.prototype,'value');"
       "d.set.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));};"
       "const addCode=async(c)=>{const q=$('#product-query');setV(q,c);await S(450);"
       "const b=$('.search-result[data-result-id]');if(b)b.click();await S(300);return !!b;};"
       "const txns=()=>JSON.parse(localStorage.getItem('kasir_transactions')||'[]');"
       "const prods=()=>JSON.parse(localStorage.getItem('kasir_products')||'[]');"
       "const stockOf=id=>{const p=prods().find(x=>x.id===id);return p?p.stock:null;};")

def wrap(tc, body):
    return "(async()=>{%s\n%s})()" % (PRE, body)

steps = []
def goto(url, settle=800):
    steps.append({"op": "goto", "url": url, "settle": settle})
def ev(label, js, timeout=25000):
    steps.append({"op": "eval", "label": label, "js": js, "timeout": timeout})

# ---------- SETUP ----------
goto("http://127.0.0.1:8000/login.html", 900)
ev("setup-clear", "localStorage.clear(); 'cleared'")
goto("http://127.0.0.1:8000/login.html", 1200)

# ---------- TC-01 ----------
ev("TC-01a login", wrap("TC-01a", """
const bad = await Auth.login('admin','salah');
const att1 = JSON.parse(localStorage.getItem('kasir_login_attempts')||'{}');
const logged = !!(att1.admin && att1.admin.count >= 1);
const good = await Auth.login('admin','admin123');
const att2 = JSON.parse(localStorage.getItem('kasir_login_attempts')||'{}');
const s = Auth.getSession();
return JSON.stringify({tc:'TC-01a', pass: bad.ok===false && bad.code==='invalid' && logged && good.ok===true && good.user.role==='admin' && !!good.user.lastLoginAt && s && s.staffCode==='ADM-0101' && !att2.admin,
 detail:{bad:bad.code, attemptLogged:logged, good:good.ok, role:good.user&&good.user.role, lastLogin:!!(good.user&&good.user.lastLoginAt), session:s&&s.staffCode, attemptsCleared:!att2.admin}});
"""))

ev("TC-01b akun nonaktif", wrap("TC-01b", """
const users = DB.getUsers();
const k = users.find(u=>u.username==='kasir');
const orig = k.isActive;
k.isActive = false; DB.saveUsers(users);
const r = await Auth.login('kasir','kasir123');
const u2 = DB.getUsers(); u2.find(u=>u.username==='kasir').isActive = orig; DB.saveUsers(u2);
return JSON.stringify({tc:'TC-01b', pass: r.ok===false && r.code==='inactive', detail:r});
"""))

# ---------- TC-02 ----------
ev("TC-02 login kasir", wrap("TC-02a", """
Auth.logout();
const r = await Auth.login('kasir','kasir123');
return JSON.stringify({tc:'TC-02a', pass: r.ok===true && r.user.role==='kasir', detail:{role:r.user&&r.user.role, staff:r.user&&r.user.staffCode}});
"""))
for page in ["laporan.html", "pengguna.html", "pengaturan.html"]:
    goto("http://127.0.0.1:8000/" + page, 900)
    ev("TC-02 redirect " + page, "JSON.stringify({tc:'TC-02', page:'%s', pass: location.pathname.endsWith('/kasir.html'), detail:{landed: location.pathname}})" % page)

# ---------- TC-03 ----------
ev("login admin lagi", wrap("login-admin", """
Auth.logout(); const r = await Auth.login('admin','admin123');
return JSON.stringify({pass:r.ok===true, detail:{ok:r.ok}});
"""))
goto("http://127.0.0.1:8000/produk.html?view=form", 1200)
ev("TC-03 kode duplikat", wrap("TC-03", """
const before = ProductStore.getProducts().length;
setV($('#product-code'),'SKU-89912345');
setV($('#product-name'),'Uji Duplikat');
const sel = $('#product-category'); sel.value = sel.options[1].value; sel.dispatchEvent(new Event('change',{bubbles:true}));
setV($('#product-purchase-price'),'1000');
setV($('#product-sale-price'),'1500');
setV($('#product-stock'),'5');
setV($('#product-min-stock'),'1');
await S(120);
$('#product-form').requestSubmit();
await S(600);
const err = $('#product-form-error');
const after = ProductStore.getProducts().length;
const txt = err ? err.textContent.trim() : '';
return JSON.stringify({tc:'TC-03', pass: !!err && err.hidden===false && /sudah digunakan/i.test(txt) && after===before,
 detail:{error:txt, before, after}});
"""))

# ---------- TC-04 ----------
ev("login kasir", wrap("login-kasir", """
Auth.logout(); const r = await Auth.login('kasir','kasir123');
return JSON.stringify({pass:r.ok===true});
"""))
goto("http://127.0.0.1:8000/kasir.html", 1200)
ev("TC-04 tambah via barcode + qty", wrap("TC-04", """
const okAdd = await addCode('89912345');
const row0 = $('#cart-items tr');
const sub0 = $('#subtotal-value').textContent.trim();
for (let i=0;i<3;i++){ const b = document.querySelector('button[data-action=increase][data-id=indomie]'); if(b) b.click(); await S(160); }
const qty = document.querySelector('button[data-action=increase][data-id=indomie]').parentElement.textContent.replace(/\\s+/g,'');
const sub1 = $('#subtotal-value').textContent.trim();
return JSON.stringify({tc:'TC-04', pass: okAdd && !!row0 && row0.innerText.includes('Indomie') && sub0==='Rp 3.000' && /4/.test(qty) && sub1==='Rp 12.000',
 detail:{added:okAdd, row:row0&&row0.innerText.replace(/\\s+/g,' ').trim().slice(0,60), subtotal1:sub0, qtyBox:qty, subtotal4:sub1}});
"""))

# ---------- TC-07 ----------
goto("http://127.0.0.1:8000/kasir.html", 1200)
ev("TC-07 qty melebihi stok", wrap("TC-07", """
await addCode('89954321');
for (let i=0;i<9;i++){ const b = document.querySelector('button[data-action=increase][data-id=aqua]'); if(b) b.click(); await S(180); }
const qtyBox = document.querySelector('button[data-action=increase][data-id=aqua]').parentElement.textContent.replace(/\\s+/g,'');
const toast = ($('#pos-toast')||{}).textContent||'';
const sub = $('#subtotal-value').textContent.trim();
return JSON.stringify({tc:'TC-07', pass: /8/.test(qtyBox) && /stok/i.test(toast) && sub==='Rp 32.000',
 detail:{qtyBox, toast:toast.trim().slice(0,120), subtotal:sub, stockAqua:stockOf('aqua')}});
"""))

# ---------- TC-06 ----------
ev("TC-06 bayar kurang", wrap("TC-06", """
$('#pay-btn').click(); await S(400);
const dlgOpen = $('#payment-dialog').open;
setV($('#cash-received-dialog'),'20000'); await S(200);
$('#finish-payment-btn').click(); await S(600);
const err = $('#dialog-cash-error');
const stillOpen = $('#payment-dialog').open;
const count = txns().length;
$('#cancel-payment-dialog').click(); await S(200);
return JSON.stringify({tc:'TC-06', pass: dlgOpen && stillOpen && !!err && err.hidden===false && /kurang/i.test(err.textContent) && count===0,
 detail:{dialogOpened:dlgOpen, stillOpen, error:err&&err.textContent.trim(), transactions:count}});
"""))

# ---------- TC-05 + TC-08 ----------
goto("http://127.0.0.1:8000/kasir.html", 1200)
ev("TC-05/08 simpan transaksi", wrap("TC-05", """
const before = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
await addCode('88822222'); await addCode('89987654'); await addCode('89954321');
const subtotal = $('#subtotal-value').textContent.trim();
$('#pay-btn').click(); await S(500);
const dialogTotal = $('#dialog-total').textContent.trim();
setV($('#cash-received-dialog'),'20000'); await S(250);
const change = $('#dialog-change').textContent.trim();
$('#finish-payment-btn').click(); await S(1200);
const receiptOpen = $('#receipt-dialog').open;
const rTotal = $('#success-total').textContent.trim();
const rChange = $('#success-change').textContent.trim();
const list = txns();
const tx = list[0]||{};
const after = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
return JSON.stringify({tc:'TC-05', pass: subtotal==='Rp 15.500' && dialogTotal==='Rp 15.500' && change==='Rp 4.500' && receiptOpen && rTotal==='Rp 15.500' && rChange==='Rp 4.500' && list.length===1 && tx.items.length===3 && tx.status==='selesai',
 tc08:{pass: after.aqua===before.aqua-1 && after.bread===before.bread-1 && after.chitato===before.chitato-1, before, after},
 detail:{subtotal, dialogTotal, change, receiptOpen, receiptTotal:rTotal, receiptChange:rChange, txId:tx.id, items:(tx.items||[]).map(i=>i.productId+'x'+i.quantity), total:tx.total, status:tx.status}});
"""))

# ---------- TC-09 ----------
goto("http://127.0.0.1:8000/riwayat.html", 1200)
ev("TC-09 cari riwayat", wrap("TC-09", """
const tx = txns()[0]||{};
const input = document.querySelector('#transaction-filter-form input[name=search]');
setV(input, tx.id); await S(250);
$('#transaction-filter-form').requestSubmit(); await S(700);
const rows = $$('#transaction-main tbody tr');
const found = rows.some(r=>r.innerText.includes(tx.id));
const link = document.querySelector('button[data-action=open-detail]');
if (link) { link.click(); await S(700); }
const detailText = ($('#transaction-main')||{}).innerText||'';
return JSON.stringify({tc:'TC-09', pass: found && rows.length===1 && detailText.includes(tx.id) && /Selesai/i.test(detailText),
 detail:{search:tx.id, rows:rows.length, found, detailHasId:detailText.includes(tx.id), statusShown:/Selesai/i.test(detailText)}});
"""))

# ---------- switch to admin ----------
ev("login admin untuk laporan/void", wrap("login-admin2", """
Auth.logout(); const r = await Auth.login('admin','admin123');
return JSON.stringify({pass:r.ok===true, detail:{role:r.user&&r.user.role}});
"""))

# ---------- TC-10 ----------
goto("http://127.0.0.1:8000/laporan.html", 1800)
ev("TC-10 laporan periode", wrap("TC-10", """
const txt = ($('#report-main')?$('#report-main').innerText:'').replace(/\\s+/g,' ');
return JSON.stringify({tc:'TC-10', pass: txt.includes('Rp 15.500') && /omzet/i.test(txt),
 detail:{hasTotal: txt.includes('Rp 15.500'), snippet: txt.slice(0,300)}});
"""))

# ---------- FR-18 (sebelum void: laporan masih berisi data) ----------
goto("http://127.0.0.1:8000/laporan.html", 1800)
ev("FR-18 ekspor CSV", wrap("FR-18", """
let captured = null;
const origCreate = URL.createObjectURL;
URL.createObjectURL = function(blob){ captured = {type: blob.type, size: blob.size}; return origCreate.call(URL, blob); };
const btn = document.querySelector('[data-action=open-export][data-format=csv]');
if (btn) btn.click(); await S(800);
const dlg = $('#export-dialog');
const open = dlg ? dlg.open : false;
const submit = $('#export-submit');
if (open && submit) { submit.click(); await S(1200); }
URL.createObjectURL = origCreate;
return JSON.stringify({tc:'FR-18', pass: open && !!captured && /csv/i.test(captured.type) && captured.size>100,
 detail:{dialogOpened:open, captured, button:!!btn}});
"""))

# ---------- TC-11 void ----------
goto("http://127.0.0.1:8000/riwayat.html", 1200)
ev("TC-11 void transaksi", wrap("TC-11", """
const tx = txns()[0]||{};
const before = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
const input = document.querySelector('#transaction-filter-form input[name=search]');
setV(input, tx.id); await S(200); $('#transaction-filter-form').requestSubmit(); await S(600);
document.querySelector('button[data-action=open-detail]').click(); await S(700);
const startBtn = document.querySelector('button[data-action=start-void]');
const canStart = !!startBtn;
if (startBtn) startBtn.click(); await S(400);
setV($('#void-reason'),'Uji regresi pembatalan'); await S(150);
$('#void-reason-form').requestSubmit(); await S(600);
const confirmDlg = $('#void-confirm-dialog').open;
$('#confirm-void-button').click(); await S(1400);
const list = txns();
const vtx = list.find(t=>t.id===tx.id)||{};
const after = {aqua:stockOf('aqua'), bread:stockOf('bread'), chitato:stockOf('chitato')};
const detailText = ($('#transaction-main')||{}).innerText||'';
return JSON.stringify({tc:'TC-11', pass: canStart && confirmDlg && vtx.status==='dibatalkan' && vtx.voidReason==='Uji regresi pembatalan' && after.aqua===before.aqua+1 && after.bread===before.bread+1 && after.chitato===before.chitato+1 && /Dibatalkan/i.test(detailText),
 detail:{canStart, confirmDlg, status:vtx.status, reason:vtx.voidReason, before, after, uiShowsVoid:/Dibatalkan/i.test(detailText)}});
"""))

# ---------- TC-10b ----------
goto("http://127.0.0.1:8000/laporan.html", 1800)
ev("TC-10b laporan tanpa void", wrap("TC-10b", """
const txt = ($('#report-main')?$('#report-main').innerText:'').replace(/\\s+/g,' ');
return JSON.stringify({tc:'TC-10b', pass: !txt.includes('Rp 15.500'), detail:{stillShows15500: txt.includes('Rp 15.500'), snippet: txt.slice(0,160)}});
"""))

# ---------- TC-12 ----------
goto("http://127.0.0.1:8000/kasir.html", 1200)
ev("TC-12 rollback gagal simpan", wrap("TC-12", """
const beforeStock = stockOf('indomie');
const beforeTx = txns().length;
const orig = Storage.prototype.setItem;
let tripped = false;
Storage.prototype.setItem = function(k,v){ if(!tripped && k==='kasir_transactions'){ tripped = true; throw new Error('simulasi penyimpanan gagal'); } return orig.call(this,k,v); };
let errorMsg = '';
try {
  ProductStore.commitSale({ id:'TRX-UJI-GAGAL-0001', createdAt:new Date().toISOString(), cashierId:2, cashierName:'Siti Aminah', paymentMethod:'Tunai', items:[{productId:'indomie', name:'Indomie Goreng Original 85g', price:3000, quantity:2, subtotal:6000}] });
} catch (e) { errorMsg = e.message; }
Storage.prototype.setItem = orig;
const afterStock = stockOf('indomie');
const afterTx = txns().length;
const movements = JSON.parse(localStorage.getItem('kasir_stock_movements')||'[]').filter(m=>m.reason==='TRX-UJI-GAGAL-0001').length;
return JSON.stringify({tc:'TC-12', pass: !!errorMsg && beforeStock===afterStock && beforeTx===afterTx && movements===0,
 detail:{threw:!!errorMsg, message:errorMsg, beforeStock, afterStock, beforeTx, afterTx, strayMovements:movements}});
"""))

# ---------- FR-14 ----------
ev("login kasir untuk diskon", wrap("login-kasir2", """
Auth.logout(); const r = await Auth.login('kasir','kasir123');
return JSON.stringify({pass:r.ok===true});
"""))
goto("http://127.0.0.1:8000/kasir.html", 1200)
ev("FR-14a diskon 20% perlu Admin", wrap("FR-14a", """
await addCode('87123456');
document.querySelector('button[data-action=discount][data-id=plastic]').click(); await S(600);
const typeSel = $('#discount-type'); typeSel.value = 'percent'; typeSel.dispatchEvent(new Event('change',{bubbles:true}));
setV($('#discount-input'),'20'); await S(200);
const sub = $$('dialog[open] button[type=submit]').find(b=>b.offsetParent!==null);
sub.click(); await S(800);
const userField = $('#discount-admin-username');
const needing = !!userField && userField.offsetParent !== null;
const stillOpen = $$('dialog[open]').length > 0;
const totalNow = $('#subtotal-value').textContent.trim();
return JSON.stringify({tc:'FR-14a', pass: needing && stillOpen && totalNow==='Rp 500',
 detail:{adminFieldVisible:needing, dialogStillOpen:stillOpen, subtotal:totalNow, openDialogs:$$('dialog[open]').length}});
"""))
ev("FR-14b diskon dengan Admin", wrap("FR-14b", """
setV($('#discount-admin-username'),'admin');
setV($('#discount-admin-password'),'admin123');
await S(200);
const btn = $$('dialog[open] button[type=submit]').find(b=>b.offsetParent!==null);
btn.click(); await S(1000);
const openDialogs = $$('dialog[open]').length;
const sub = $('#subtotal-value').textContent.trim();
const total = $('#total-value').textContent.trim();
return JSON.stringify({tc:'FR-14b', pass: openDialogs===0 && sub==='Rp 500' && total==='Rp 400',
 detail:{openDialogs, subtotal:sub, total}});
"""))

# ---------- FR-09 ----------
ev("login admin untuk pengguna", wrap("login-admin3", """
Auth.logout(); const r = await Auth.login('admin','admin123');
return JSON.stringify({pass:r.ok===true});
"""))
goto("http://127.0.0.1:8000/pengguna.html", 1600)
ev("FR-09 proteksi admin sendiri", wrap("FR-09", """
const rows = $$('tbody tr');
const adminRow = rows.find(r=>r.innerText.includes('ADM-0101'));
const toggle = adminRow ? [...adminRow.querySelectorAll('button')].find(b=>/aktif/i.test(b.textContent)) : null;
const label = toggle ? toggle.textContent.trim() : '';
if (toggle) { toggle.click(); await S(700); }
const dlg = $('#protection-dialog');
const open = dlg ? dlg.open : false;
const text = dlg ? dlg.innerText.replace(/\\s+/g,' ') : '';
const stillActive = (DB.getUsers().find(u=>u.username==='admin')||{}).isActive === true;
if (open) { const c = document.querySelector('[data-action=close-protection]'); if (c) c.click(); await S(200); }
return JSON.stringify({tc:'FR-09', pass: rows.length>=2 && !!toggle && open && /tidak dapat menonaktifkan akun sendiri/i.test(text) && stillActive,
 detail:{rows:rows.length, buttonLabel:label, dialogOpen:open, message:text.slice(0,120), adminStillActive:stillActive}});
"""))

# ---------- FR-10 ----------
goto("http://127.0.0.1:8000/stok.html", 1600)
ev("FR-10 alasan wajib", wrap("FR-10", """
const adjust = document.querySelector('button[data-action=adjust]');
if (!adjust) return JSON.stringify({tc:'FR-10', pass:false, detail:{reason:'no adjust button'}});
const pid = adjust.getAttribute('data-id');
adjust.click(); await S(800);
const hasReason = !!$('#adjust-reason');
const reviewDisabledNoReason = $('#review-adjustment').disabled;
setV($('#adjust-amount'),'5'); await S(300);
const stillDisabled = $('#review-adjustment').disabled;
const reasonSel = $('#adjust-reason'); reasonSel.value = reasonSel.options[1].value; reasonSel.dispatchEvent(new Event('change',{bubbles:true})); await S(300);
const enabledAfter = !$('#review-adjustment').disabled;
const stockBefore = stockOf(pid);
$('#review-adjustment').click(); await S(800);
const saveBtn = document.querySelector('button[data-action=save-adjustment]');
const reviewShown = !!saveBtn;
if (saveBtn) { saveBtn.click(); await S(1200); }
const stockAfter = stockOf(pid);
return JSON.stringify({tc:'FR-10', pass: hasReason && reviewDisabledNoReason && stillDisabled && enabledAfter && reviewShown && stockAfter===stockBefore+5,
 detail:{product:pid, hasReason, reviewDisabledNoReason, stillDisabledWithoutReason:stillDisabled, enabledAfterReason:enabledAfter, reviewShown, stockBefore, stockAfter}});
"""))

# ---------- FR-11 ----------
goto("http://127.0.0.1:8000/pengaturan.html", 1600)
ev("FR-11 pengaturan tersimpan", wrap("FR-11", """
const forms = $$('main form').map(f=>f.id);
const nameInput = $$('main input').find(i=>/nama|store-name|storeName/i.test(i.id+' '+i.name));
const before = nameInput ? nameInput.value : '';
if (nameInput) { setV(nameInput, before + ' X'); await S(200); }
const saveBtn = document.querySelector('main form button[type=submit]');
if (saveBtn) { saveBtn.click(); await S(900); }
const stored = JSON.parse(localStorage.getItem('kasir_settings')||'{}');
const persisted = JSON.stringify(stored).includes('X');
if (nameInput && before) { setV(nameInput, before); await S(150); if (saveBtn) { saveBtn.click(); await S(700); } }
return JSON.stringify({tc:'FR-11', pass: !!nameInput && persisted, detail:{forms, field:nameInput&&nameInput.id, persisted}});
"""))

# ---------- FR-16 cetak ulang struk ----------
goto("http://127.0.0.1:8000/riwayat.html", 1400)
ev("FR-16 cetak ulang struk", wrap("FR-16", """
document.querySelector('button[data-action=open-detail]').click(); await S(800);
const reprint = document.querySelector('button[data-action=open-receipt]');
if (reprint) { reprint.click(); await S(700); }
const receipt = $('#receipt-dialog');
const open = receipt ? receipt.open : false;
const paper = $('#receipt-paper-content');
const txt = paper ? paper.innerText.replace(/\\s+/g,' ') : '';
let cssPrint = false;
for (const s of document.styleSheets){ try { cssPrint = cssPrint || [...s.cssRules].some(r=>r.cssText && r.cssText.includes('receipt-paper') && r.cssText.includes('visibility')); } catch(e){} }
return JSON.stringify({tc:'FR-16', pass: open && txt.length>20 && cssPrint, detail:{dialogOpen:open, hasPrintCss:cssPrint, snippet:txt.slice(0,120)}});
"""))

# ---------- FR-19 ----------
goto("http://127.0.0.1:8000/pengguna.html", 1600)
ev("FR-19 profil sendiri", wrap("FR-19", """
const tab = document.querySelector('button[data-action=show-profile]');
if (tab) { tab.click(); await S(700); }
const form = $('#profile-form');
const pwdForm = $('#profile-password-form');
return JSON.stringify({tc:'FR-19', pass: !!form && !!pwdForm, detail:{tab:!!tab, profileForm:!!form, passwordForm:!!pwdForm, ids:$$('main form').map(f=>f.id)}});
"""))

# ---------- NFR-01 ----------
goto("http://127.0.0.1:8000/dashboard.html", 1800)
ev("NFR-01 font floor + dashboard", wrap("NFR-01", """
const small = $$('*').filter(e=>{ if(!e.textContent || !e.textContent.trim()) return false; const st=getComputedStyle(e); if(st.display==='none'||st.visibility==='hidden') return false; return parseFloat(st.fontSize) < 13.5; });
const chart = !!document.querySelector('svg');
const errs = window.__errs || [];
return JSON.stringify({tc:'NFR-01', pass: small.length===0 && errs.length===0 && chart, detail:{elementsUnder135:small.length, sample: small.slice(0,3).map(e=>e.tagName+'.'+e.className+' '+getComputedStyle(e).fontSize), chart, errors:errs}});
"""))

out = pathlib.Path(__file__).with_name("murni-steps.json")
out.write_text(json.dumps(steps), encoding="utf-8")
print("wrote", out, len(steps), "steps")
