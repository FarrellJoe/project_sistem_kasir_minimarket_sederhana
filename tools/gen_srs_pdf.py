"""Terbitkan SRS dari Markdown. Gunakan --html untuk melewati pencetakan."""
from pathlib import Path
from html import escape
import re
import sys
import tempfile
import subprocess
import shutil
import os

DOCS = Path(__file__).resolve().parents[1] / 'docs'
NAME = 'SRS'
PDF = DOCS / (NAME + '.pdf')
HTML = DOCS / 'srs.html'
FONTS = ''.join(
    f'@font-face{{font-family:{family};font-weight:{w};src:url("assets/fonts/{family.lower()}-{w}.ttf")}}'
    for family, weights in [('Inter', [400, 500, 600, 700]), ('Poppins', [600, 700])]
    for w in weights
)
CSS = """
@page { size:A4; margin:0 }
* { box-sizing:border-box }
body { background:#e2e8f0; margin:0; color:#1e293b; font:10pt/1.5 Inter,Arial,sans-serif;
       print-color-adjust:exact; -webkit-print-color-adjust:exact }
article { width:210mm; height:297mm; padding:14mm 16mm 16mm; margin:8mm auto;
 background:white; position:relative; break-after:page }
article:last-child {break-after:auto}
header,footer {display:flex;justify-content:space-between; align-items:center;color:#475569;
 font-size:8pt; font-weight:600; letter-spacing:.06em}
header {height:10mm; border-bottom:1px solid #cbd5e1; padding-bottom:3mm}
header strong {font:700 12pt Poppins;color:#312e81}
footer {position:absolute;left:16mm;right:16mm;bottom:10mm;border-top:1px solid #cbd5e1;padding-top:3mm}
main {padding-top:7mm}
.c00 tbody tr a {color:#312e81}
.c07 td a, .c02 td a {display:inline-block; padding:0 1px}
h2,h3,h1 {font-family:Poppins;color:#312e81;line-height:1.25}
h2 {font-size:18pt; margin:0 0 6mm}
h3 {font-size:12.5pt;margin:6mm 0 2mm}
p {margin:0 0 3.5mm}
a {color:#4338ca;text-decoration:underline;text-underline-offset:2px;font-weight:600}
table {border-collapse:collapse;width:100%;font-size:9.3pt;line-height:1.43;margin-bottom:4mm}
th,td {text-align:left;padding:2.55mm 2.7mm;vertical-align:top;border-bottom:1px solid #e2e8f0}
th {background:#312e81;color:white;font-size:8.6pt;font-weight:600}
td:first-child {color:#312e81;font-weight:600;width:24%}
tbody tr:nth-child(even){background:#f4f6fc}
blockquote {margin:5mm 0 0; padding:4mm 5mm; border-left:3px solid #4f46e5; background:#eef2ff; color:#312e81}
.c05 p,.c05 blockquote {font-size:9.3pt;line-height:1.4}
figure {margin:5mm 0;display:flex;justify-content:center}
figure img {width:100%;height:auto;max-height:184mm;object-fit:contain}
.c02 table,.c07 table,.c08 table {table-layout:fixed;font-size:9pt}
.c02 td,.c07 td,.c08 td {padding:2.2mm}
.c02 th:first-child {width:13%}
.c02 th:nth-child(2){width:43%}
.c02 th:nth-child(3){width:12%}
.c02 th:nth-child(4){width:17%}
.c02 th:nth-child(5){width:15%}
.c07 th:first-child {width:15%}
.c07 th:nth-child(2){width:33%}
.c07 th:nth-child(3){width:39%}
.c07 th:last-child{width:13%}
.c07 td:first-child {font-size:8.4pt}
.c07 td:first-child b {display:block;font-size:9.4pt}
.mutu th:nth-child(2){width:52%}
.mutu th:last-child{width:33%}
.c08 th:first-child {width:23%}
.c08 th:nth-child(2):not(:last-child){width:15%}
.c09 table {font-size:9.3pt; line-height:1.25}
.c09 td {padding:1.7mm 3mm}
.c09 td:first-child {width:15%}
.c09 td:last-child {width:28%}
.c03 td {padding:3.3mm;line-height:1.55}
.c03 td:first-child {width:21%}
.c03 h3 {margin-top:7mm}
.c03 p {font-size:9pt;color:#475569}
.c05 figure {padding:1.5mm; margin:3mm 0;border:1px solid #e2e8f0;border-radius:3mm}
.cover {padding-top:21mm;background:linear-gradient(180deg,#312e81 0,#312e81 39%,white 39%,white 100%)}
.cover main {padding-top:0}
.cover h1 {color:white;font-size:40pt;margin:9mm 0 2mm}
.cover p:nth-of-type(1){font-size:15pt;color:#c7d2fe}
.cover p:nth-of-type(2){color:white;font:600 18pt Poppins;margin:0 0 7mm}
.cover p:nth-of-type(3){font-size:10pt;color:white}
.cover p:nth-of-type(4){margin:25mm 0 7mm;font-weight:600;color:#312e81}
.cover p:last-child {margin-top:10mm}
.cover img {width:18mm;height:18mm;background:#fff;border-radius:4mm;padding:3mm}
.cover td:first-child {width:32%}
.cover table {font-size:10pt}
.cover td {padding:3mm}
@media print {body {background:white}article{margin:0}}
"""
def inline(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escape(s))
    return re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2">\1</a>', s)

def block(s):
    s = s.strip()
    if s.startswith('|'):
        rows = [[inline(cell.strip()) for cell in row.strip('|').split('|')] for row in s.splitlines()]
        assert all(len(r)==len(rows[0]) for r in rows), rows[0]
        def row(cells, tag):
            return '<tr>'+''.join(f'<{tag}>{v}</{tag}>' for v in cells)+'</tr>'
        if rows[0][0]=='Bab':
            for row_data in rows[1:]:
                dest=row_data[-1].split('–')[0]
                row_data[1]=f'<a href="#p{dest}">{row_data[1]}</a>'
        return '<table><thead>'+row(rows[0],'th')+'</thead><tbody>'+''.join(row(r,'td') for r in rows[2:])+'</tbody></table>'
    if s.startswith('!['):
        alt, path = re.fullmatch(r'!\[(.*?)\]\((.*?)\)',s).groups()
        assert (DOCS/path).exists()
        return f'<figure><img src="{path}" alt="{escape(alt)}"></figure>'
    for start,tag in [('# ','h1'),('## ','h2'),('### ','h3'),('> ','blockquote')]:
        if s.startswith(start):
            return f'<{tag}>'+inline(s[len(start):])+f'</{tag}>'
    return '<p>'+inline(s)+'</p>'

def publish():
    pages=(DOCS/(NAME+'.md')).read_text(encoding='utf8').strip().split('<!-- halaman -->')
    rendered=[]
    for i, page in enumerate(pages,1):
        title=page.strip().splitlines()[0]
        cls='cover' if i==1 else 'c'+title[3:5]
        if 'Kriteria mutu' in title:
            cls+=' mutu'
        header='<header><strong>Brahamart</strong><span>SPESIFIKASI KEBUTUHAN PERANGKAT LUNAK</span></header>'
        body=''.join(block(s) for s in page.strip().split('\n\n') if s.strip())
        if i==1:
            header=''
            body='<img src="../versi-lanjutan/public/brand/logo-symbol@2x.png" alt="Logo Brahamart">'+body
        footer=f'<footer><span>SATU UNIVERSITY &nbsp; / &nbsp; WEB BASED PROGRAMMING</span><span>SRS &nbsp; • &nbsp; {i:02} / {len(pages)}</span></footer>'
        rendered.append(f'<article id="p{i}" class="{cls}">{header}<main>{body}</main>{footer}</article>')
    # Fit individual pages only after fonts and vector diagrams have loaded.
    script="""<script>
    window.addEventListener('load',async()=>{
      await document.fonts.ready;
      for(const a of document.querySelectorAll('article')){
        const main=a.querySelector('main'),footer=a.querySelector('footer');
        const available=footer.getBoundingClientRect().top-main.getBoundingClientRect().top-18;
        if(main.offsetHeight>available)main.style.zoom=Math.floor(available/main.offsetHeight*100)/100;
      }
    });
    </script>"""
    HTML.write_text('<!doctype html><html lang="id"><meta charset="utf-8"><title>Brahamart | SRS</title><style>'+FONTS+CSS+'</style><body>'+''.join(rendered)+script+'</body></html>',encoding='utf8')
    print(len(pages), 'pages', HTML)
    if '--html' in sys.argv:
        return
    candidates=[os.getenv('CHROME'),shutil.which('google-chrome'),shutil.which('chromium'),
                r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    browser=next(p for p in candidates if p and Path(p).is_file())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        dest=Path(profile)/'srs.pdf'
        subprocess.run([browser,'--headless=new','--disable-gpu','--no-first-run',
                        '--user-data-dir='+profile,'--allow-file-access-from-files',
                        '--virtual-time-budget=15000','--no-pdf-header-footer',
                        '--print-to-pdf='+str(dest),HTML.as_uri()],check=True,timeout=180,capture_output=True)
        shutil.copyfile(dest,PDF)
    print(PDF,PDF.stat().st_size)

if __name__=='__main__':
    publish()
