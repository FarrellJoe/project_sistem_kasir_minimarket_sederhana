"""Hasilkan PDF SRS dari markdown, dengan diagram SVG dan font brand lokal.

    python3 tools/gen_srs_pdf.py            # tulis docs/srs.html + PDF
"""
from __future__ import annotations

import html
import os
import re
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, "docs")
MD = os.path.join(DOCS, "SRS Website Sistem Kasir Minimarket Sederhana.md")
HTML_OUT = os.path.join(DOCS, "srs.html")
PDF_OUT = os.path.join(DOCS, "SRS Website Sistem Kasir Minimarket Sederhana v1.9.pdf")
EDGE = r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"

FONTS = "".join(
    f'@font-face {{ font-family: "{fam}"; '
    f'src: url("assets/fonts/{fam.lower()}-{w}.ttf") format("truetype"); '
    f'font-weight: {w}; font-style: normal; font-display: block; }}\n'
    for fam, w in [("Inter", 400), ("Inter", 500), ("Inter", 600), ("Inter", 700),
                   ("Poppins", 600), ("Poppins", 700)]
)

CSS = f"""
{FONTS}
@page {{ size: A4; margin: 17mm 15mm 16mm 15mm; }}
@page :first {{ margin-top: 22mm; }}
* {{ box-sizing: border-box; }}
body {{ font-family: 'Inter', 'Segoe UI', sans-serif; font-size: 9.6pt; line-height: 1.52;
        color: #1E293B; margin: 0; }}
h1 {{ font-family: 'Poppins', 'Segoe UI', sans-serif; font-size: 21pt; line-height: 1.2;
      margin: 0 0 2px; color: #312E81; }}
h2 {{ font-family: 'Poppins', 'Segoe UI', sans-serif; font-size: 13.5pt; margin: 22px 0 8px;
      padding-bottom: 4px; border-bottom: 2px solid #E0E7FF; color: #4338CA;
      page-break-after: avoid; break-after: avoid; }}
h3 {{ font-family: 'Poppins', 'Segoe UI', sans-serif; font-size: 11.2pt; margin: 16px 0 6px;
      color: #1E293B; page-break-after: avoid; break-after: avoid; }}
p {{ margin: 0 0 8px; }}
ul, ol {{ margin: 0 0 9px; padding-left: 20px; }}
li {{ margin: 0 0 3px; }}
strong {{ font-weight: 600; color: #111C2D; }}
code {{ font-family: Consolas, monospace; font-size: 8.6pt; background: #F1F5F9;
        padding: 1px 4px; border-radius: 3px; }}
table {{ border-collapse: collapse; width: 100%; margin: 6px 0 12px; font-size: 8.8pt; }}
th, td {{ border: 1px solid #CBD5E1; padding: 4px 6px; text-align: left; vertical-align: top; }}
th {{ background: #EEF2FF; font-weight: 600; color: #312E81; }}
tr {{ page-break-inside: avoid; break-inside: avoid; }}
img {{ display: block; width: 100%; max-width: 100%; height: auto; margin: 8px 0 2px; }}
p > img + em, p em {{ color: #64748B; }}
figure {{ margin: 6px 0 14px; page-break-inside: avoid; break-inside: avoid; }}
figure img {{ margin-bottom: 4px; }}
figcaption {{ font-size: 8.6pt; color: #64748B; }}
hr {{ border: 0; border-top: 1px solid #E2E8F0; margin: 14px 0; }}
.small {{ font-size: 8.6pt; color: #64748B; }}
"""


def inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    t = t.replace("\\|", "|")
    return t


def convert(md: str) -> str:
    out = []
    lines = md.splitlines()
    i = 0
    para = []

    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush_para(); i += 1; continue
        if line.startswith("| ") and i + 1 < len(lines) and set(lines[i + 1].replace(" ", "")) <= set("|-:"):
            flush_para()
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) +
                       "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows) +
                       "</tbody></table>")
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            flush_para()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1; continue
        if line.startswith("<img"):
            flush_para()
            src = re.search(r'src="([^"]+)"', line).group(1)
            alt = (re.search(r'alt="([^"]*)"', line) or [None, ""])[1]
            caption = ""
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and re.match(r"^\*[^*]+\*$", lines[j].strip()):
                caption = lines[j].strip().strip("*")
                i = j
            out.append(f'<figure><img src="{src}" alt="{html.escape(alt)}">'
                       f'<figcaption>{inline(caption)}</figcaption></figure>')
            i += 1; continue
        if line.startswith("- "):
            flush_para()
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].strip()); i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s", line):
            flush_para()
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i]):
                items.append(re.sub(r"^\d+\.\s", "", lines[i]).strip()); i += 1
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>")
            continue
        if line.strip() == "---":
            flush_para(); out.append("<hr>"); i += 1; continue
        para.append(line.strip()); i += 1
    flush_para()
    return "\n".join(out)


def main() -> int:
    with open(MD, encoding="utf-8") as fh:
        md = fh.read()
    body = convert(md)
    doc = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<title>SRS — Website Sistem Kasir Minimarket Sederhana</title>
<style>{CSS}</style></head><body>{body}</body></html>"""
    with open(HTML_OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    url = "file:///" + HTML_OUT.replace("\\", "/")
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
           "--virtual-time-budget=12000", "--no-pdf-header-footer",
           f"--print-to-pdf={PDF_OUT}", url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    ok = os.path.exists(PDF_OUT)
    print(f"html  : {HTML_OUT}")
    print(f"pdf   : {PDF_OUT} ({os.path.getsize(PDF_OUT) if ok else 0} bytes)")
    if not ok:
        print(r.stderr[-500:])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
