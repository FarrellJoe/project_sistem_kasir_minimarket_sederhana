// Diagram SRS Brahamart. Jalankan dengan node tools/gen_srs_diagrams.mjs.
import { mkdirSync, writeFileSync } from 'node:fs';
const dir = new URL('../docs/diagrams/', import.meta.url);
mkdirSync(dir, {recursive:true});
const ink='#25324a', edge='#394965', light='#eef2ff', gold='#fff5d9';
let svg='';
function path(d, tip='', dashed=false, fill='none') {
  svg+='<path d="'+d+'" stroke="'+edge+'" stroke-width="1.8" fill="'+fill+'"'+
    (tip?' marker-end="url(#'+tip+')"':'')+(dashed?' stroke-dasharray="7 5"':'')+'/>';
}
function box(x,y,w,h,fill='white',r=0) {
  svg+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+edge+'" stroke-width="1.6"/>';
}
function oval(x,y,a,b,fill='white'){
  svg+='<ellipse cx="'+x+'" cy="'+y+'" rx="'+a+'" ry="'+b+'" fill="'+fill+'" stroke="'+edge+'" stroke-width="1.7"/>';
}
function text(x,y,v,size=18,bold=false,align='middle'){
  let lines=v.split('|');
  lines.forEach((l,i)=>{
    let baseline=y+size*.34+(i-(lines.length-1)/2)*(size+4);
    svg+='<text x="'+x+'" y="'+baseline+'" fill="'+ink+'" text-anchor="'+align+'" font-family="Arial,sans-serif" font-size="'+size+'" font-weight="'+(bold?700:400)+'">'+l.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</text>';
  });
}
function save(file,title,h,w=960) {
  const defs=['solid','open','general'].map((id,i)=>
    '<marker id="'+id+'" refX="10" refY="5" markerWidth="10" markerHeight="10" orient="auto" viewBox="-1 -1 12 12"><path d="M0 0L10 5L0 10'+(i===1?'':'Z')+'" stroke="'+edge+'" fill="'+[edge,'none','white'][i]+'"/></marker>').join('');
  writeFileSync(new URL(file+'.svg',dir),'<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'"><title>'+title+'</title><defs>'+defs+'</defs>'+svg+'</svg>\n');
  svg='';
}
function actor(x,y,name){
  oval(x,y-37,12,12);
  path('M'+x+' '+(y-25)+'v38m-24 -27h48M'+x+' '+(y+13)+'l-19 25M'+x+' '+(y+13)+'l19 25');
  text(x,y+56,name,20,true);
}
const common=['01  Masuk dan keluar','05  Periksa stok','07  Susun keranjang','08  Terapkan diskon','09  Konfirmasi pembayaran','10  Catat penjualan','11  Serahkan struk','12  Telusuri riwayat','20  Perbarui profil','21  Ganti password','22  Pulihkan tampilan'];
const admin=['02  Lihat dashboard','03  Kelola produk','04  Kelola kategori','06  Sesuaikan stok','13  Batalkan penjualan','14  Analisis penjualan','15  Ekspor laporan','16  Kelola akun','17  Reset password staf','18  Atur toko','19  Unduh cadangan'];
box(184,8,592,793);
text(480,34,'Sistem Kasir Brahamart',21,true);
actor(53,415,'Kasir');
actor(907,415,'Admin');
for(let i=0;i<11;i++){
  const y=83+i*69;
  path('M77 401L202 '+y+'M883 401L758 '+y);
  oval(335,y,133,27,light);
  oval(625,y,133,27,gold);
  text(335,y,common[i],17);
  text(625,y,admin[i],17);
}
path('M907 496V842H53V496','general');
save('use-case','Use case dan generalisasi peran',862);

// Satu cabang keluar mengakhiri aktivitas. Cabang ulang masuk lewat merge.
function activity(id,title,steps,finish){
  let y=27;
  const x=315;
  oval(x,y,11,11,ink);
  y+=11;
  function down(to){path('M315 '+y+'V'+to,'open');y=to}
  function final(x,y){oval(x,y,13,13);oval(x,y,8,8,ink)}
  function diamond(y){path('M315 '+(y-18)+'l27 18 -27 18 -27 -18Z', '',false,gold)}
  for(let [label,ok,bad,other,retry] of steps){
    let back;
    if(retry){
      down(y+42);
      back=y+18;diamond(back);y+=36;
    }
    down(y+25);
    box(93,y,444,56,light,16);text(x,y+28,label,19,true);y+=56;
    if(!ok)continue;
    down(y+26);let cy=y+18;diamond(cy);y+=36;
    path('M342 '+cy+'H638','open');
    text(488,cy-16,'['+bad+']',17);
    box(638,cy-31,290,62,'#fff7e8',16);
    text(783,cy,other,17);
    if(retry)path('M783 '+(cy-31)+'V'+back+'H342','open');
    else {path('M783 '+(cy+31)+'v22','open');final(783,cy+66)}
    text(328,y+21,'['+ok+']',17,false,'start');
    path('M315 '+y+'v27');y+=27;
  }
  down(y+26);
  box(93,y,444,56,'#e1f5ee',16);text(x,y+28,finish,19,true);y+=56;
  down(y+28);final(x,y+13);
  save('activity-'+id,title,y+36);
}
activity('login','Masuk dan sesi',[
 ['Periksa sesi saat membuka aplikasi','sesi tidak berlaku','sesi berlaku','Buka rute yang diizinkan'],
 ['Masukkan identitas dan password','lengkap','ada kolom kosong','Lengkapi kolom wajib',true],
 ['Periksa batas percobaan','tidak terkunci','terkunci','Tampilkan sisa waktu'],
 ['Validasi kredensial','cocok','tidak cocok','Catat kegagalan dan kunci|pada percobaan kelima'],
 ['Periksa status akun','aktif','nonaktif','Tolak akses'],
 ['Simpan sesi dan buka halaman peran']
],'Akhiri sesi saat keluar atau kedaluwarsa');
activity('transaksi','Transaksi di terminal kasir',[
 ['Pilih produk dan jumlah','tersedia','tidak tersedia','Koreksi barang atau jumlah',true],
 ['Tinjau keranjang dan diskon','lanjut','pembatalan dikonfirmasi','Kosongkan keranjang'],
 ['Pilih metode dan periksa pembayaran','pembayaran sesuai','tunai kurang','Tampilkan kekurangan|dan koreksi nominal',true],
 ['Konfirmasi dan periksa ulang produk','data sesuai','harga, status atau stok berubah','Tolak penyimpanan|dan pertahankan keranjang'],
 ['Tulis stok, mutasi dan transaksi','berhasil','gagal','Coba pulihkan data awal|dan tampilkan kesalahan']
],'Buka struk dan kosongkan keranjang');
activity('stok','Penyesuaian persediaan',[
 ['Buka Stok dan periksa peran','Admin','Kasir','Tampilkan saldo dan mutasi|tanpa aksi tulis'],
 ['Pilih produk dan catat saldo awal'],
 ['Isi jenis, jumlah dan alasan','valid','isian tidak valid','Perbaiki isian',true],
 ['Bandingkan saldo saat ini dengan awal','sama','berubah atau produk hilang','Tolak perubahan|dan minta muat ulang'],
 ['Hitung saldo akhir','saldo ≥ 0','saldo < 0','Tolak pengurangan']
],'Simpan saldo dan mutasi penyesuaian');
activity('laporan','Laporan dan ekspor',[
 ['Pilih periode, kasir dan kategori','awal ≤ akhir','awal > akhir','Nonaktifkan ekspor|dan koreksi tanggal',true],
 ['Saring transaksi selesai dan baris produk','ada hasil','tanpa hasil','Tampilkan ringkasan nol|dan status kosong'],
 ['Alokasikan nilai dan hitung indikator'],
 ['Tampilkan grafik dan rincian','ekspor dipilih','tanpa ekspor','Tinjau hasil di layar'],
 ['Bentuk berkas sesuai pilihan CSV atau PDF']
],'Unduh laporan melalui browser');
activity('void','Pembatalan transaksi tersimpan',[
 ['Buka detail transaksi','Admin dan selesai','Kasir atau sudah batal','Tampilkan detail|tanpa aksi void'],
 ['Pilih Void transaksi','lanjut','batal','Tutup tanpa perubahan'],
 ['Isi alasan dan konfirmasi','1–240 karakter','alasan tidak valid','Tampilkan validasi|dan perbaiki alasan',true],
 ['Periksa kembali transaksi','masih selesai','hilang atau sudah batal','Tolak void|tanpa mengubah stok'],
 ['Pulihkan stok dan catat mutasi void']
],'Simpan status batal dan perbarui rekap');

// Interaksi sinkron dan balasan. Bingkai break menghentikan urutan bila validasi gagal.
box(4,5,952,925);
function fragment(x,y,w,h,kind,guard){
  box(x,y,w,h,'none');
  path('M'+x+' '+y+'h96v16l-12 12h-84Z','',false,light);
  text(x+42,y+14,kind,16,true);
  text(x+110,y+16,guard,17,true,'start');
}
fragment(4,5,952,925,'sd','Penyimpanan penjualan');
const participants=[95,335,594,856];
['petugas:Petugas',':KasirUI',':LayananLokal',':localStorage'].forEach((v,i)=>{
 let x=participants[i];box(x-85,55,170,48,light);text(x,79,v,18,true);path('M'+x+' 103V910','',true);
});
function active(i,y,end){box(participants[i]-6,y,12,end-y,'#dfe6ff')}
function msg(a,b,y,v,reply=false){
 let sign=a<b?1:-1;
 path('M'+(participants[a]+6*sign)+' '+y+'H'+(participants[b]-6*sign),reply?'open':'solid',reply);
 text((participants[a]+participants[b])/2,y-14,v,16);
}
active(0,135,890);active(1,150,882);active(2,202,838);
active(3,248,293);active(3,461,502);active(3,570,601);active(3,804,824);
msg(0,1,150,'Bayar & simpan');msg(1,2,202,'commitSale(data)');
msg(2,3,248,'Baca produk');msg(3,2,293,'Harga, stok, status',true);
fragment(18,319,917,107,'break','[validasi gagal]');
msg(2,1,375,'Tolak transaksi',true);msg(1,0,413,'Pesan koreksi',true);
msg(2,3,461,'Baca nomor dan nilai awal');msg(3,2,502,'Data awal',true);
fragment(492,518,448,94,'loop','[tiap kunci, sampai gagal]');
msg(2,3,570,'setItem(kunci, nilai)');msg(3,2,601,'Hasil tulis',true);
fragment(18,631,917,274,'alt','[semua berhasil]');
msg(2,1,694,'Transaksi selesai',true);msg(1,0,733,'Struk',true);
path('M18 751H935','',true);text(128,773,'[penulisan gagal]',17,true,'start');
msg(2,3,804,'Pulihkan tiga nilai awal');msg(3,2,824,'',true);msg(2,1,838,'Kesalahan simpan',true);msg(1,0,882,'Pesan gagal',true);
save('sequence-transaksi','Urutan penyimpanan penjualan',936);

// Diagram kelas. Operasi berada di kompartemen ketiga.
function klass(x,y,name,attrs,ops){
 box(x,y,260,173);box(x,y,260,39,light);text(x+130,y+20,name,19,true);
 attrs.forEach((v,i)=>text(x+12,y+58+i*23,'− '+v,16,false,'start'));
 path('M'+x+' '+(y+118)+'h260');
 ops.forEach((v,i)=>text(x+12,y+136+i*21,'+ '+v,16,false,'start'));
}
klass(8,12,'Pengguna',['id: ID','role: Peran','isActive: Boolean'],['login()','changePassword()']);
klass(350,12,'Keranjang',['items: Baris [0..*]','discount: Diskon'],['addItem()','setQuantity()']);
klass(692,12,'Pengaturan',['vatRate: Number','roundTo100: Boolean','paymentMethods: List'],['saveSettings()']);
klass(8,310,'Transaksi',['id: String','status: Status','total: Number'],['commitSale()','voidTransaction()']);
klass(350,310,'ItemTransaksi',['quantity: Integer','price: Number','subtotal: Number'],[]);
klass(692,310,'Produk',['id: ID','stock: Integer','minStock: Integer'],['saveProduct()','toggleProduct()']);
klass(8,608,'Laporan',['revenue: Number','transactionCount: Integer'],['buildReport()']);
klass(350,608,'MutasiStok',['quantity: Integer','stockBefore: Integer','stockAfter: Integer'],['adjustStock()']);
klass(692,608,'Kategori',['id: ID','name: String'],['saveCategory()']);
function relation(d,x,y,a,b,horizontal=false){
 path(d);
 if(horizontal){text(x+18,y-15,a,16);text(x+60,y-15,b,16)}
 else {text(x+12,y+17,a,16,false,'start');text(x+12,y+109,b,16,false,'start')}
}
relation('M138 185V310',138,185,'1','0..*');
relation('M268 97H350',268,97,'1','0..1',true);
path('M610 97H692','open',true);
text(651,78,'aturan',15);
path('M480 185V310','open',true);text(493,245,'membentuk',16,false,'start');
path('M268 394l15 -9 15 9 -15 9Z','',false,ink);
path('M298 394H350');text(277,375,'1',16);text(328,375,'1..*',16);
relation('M610 394H692',610,394,'0..*','1',true);
path('M138 608V483','open',true);text(151,548,'merangkum',16,false,'start');
relation('M822 483V608',822,483,'0..*','1');
path('M480 608V541H654V455H692');text(492,590,'0..*',16,false,'start');text(674,441,'1',16);
save('class-diagram','Kelas konseptual dan hubungan domain',796);

// ERD logis. Setiap ujung relasi memiliki penanda minimum dan maksimum.
function entity(x,y,name,attrs){
 box(x,y,258,158);box(x,y,258,38,light);text(x+129,y+19,name,18,true);
 attrs.forEach((v,i)=>text(x+11,y+58+i*26,v,16,false,'start'));
}
entity(8,10,'Sesi',['FK  userId','lastActivityAt','expiresAt']);
entity(351,10,'Pengguna',['PK  id','staffCode','username','role, isActive']);
entity(694,10,'MutasiStok',['PK  id','FK  productId','FK  userId','quantity, reason']);
entity(8,295,'Pengaturan',['Objek tunggal','storeName, vatRate','paymentMethods','receiptPaperSize']);
entity(351,295,'Transaksi',['PK  id','FK  cashierId','createdAt, total','status, voidReason']);
entity(694,295,'Produk',['PK  id','FK  categoryId','code, salePrice','stock, minStock']);
entity(8,580,'Aktivitas',['FK  userId (opsional)','at, action','entity, entityId']);
entity(351,580,'ItemTransaksi',['Bagian dari items[]','FK  productId','quantity, price','subtotal, purchasePrice']);
entity(694,580,'Kategori',['PK  id','name']);
function end(x,y,angle,type){
 svg+='<g transform="translate('+x+' '+y+') rotate('+angle+')">';
 if(type.endsWith('*'))path('M0 -11L19 0L0 11');
 else path('M10 -11V11');
 if(type[0]==='0')oval(28,0,7,7);
 else path('M26 -11V11');
 svg+='</g>';
}
function rel(d,a,b){path(d);end(...a);end(...b)}
rel('M266 89H351',[266,89,0,'01'],[351,89,180,'11']);
rel('M609 89H694',[609,89,0,'11'],[694,89,180,'0*']);
rel('M480 168V295',[480,168,90,'11'],[480,295,-90,'0*']);
rel('M823 168V295',[823,168,90,'0*'],[823,295,-90,'11']);
rel('M480 453V580',[480,453,90,'11'],[480,580,-90,'1*']);
rel('M823 453V580',[823,453,90,'0*'],[823,580,-90,'11']);
rel('M609 659H650V374H694',[609,659,0,'0*'],[694,374,180,'11']);
rel('M137 580V520H307V139H351',[137,580,-90,'0*'],[351,139,180,'01']);
text(495,231,'melayani',16,false,'start');text(495,518,'memuat',16,false,'start');
text(838,231,'merujuk',16,false,'start');text(838,518,'tergolong',16,false,'start');
text(221,502,'pelaku',16);
save('erd','ERD logis Brahamart',750);
