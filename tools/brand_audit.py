"""Audit brand: hex, radius, font, css var, dan kelas Tailwind.

Dipakai oleh test di tools/uji/ dan sebagai CLI:
    python3 tools/brand_audit.py --mode css --root versi-murni
    python3 tools/brand_audit.py --mode jsx --root versi-lanjutan
Exit 1 bila ada temuan.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import namedtuple

Finding = namedtuple("Finding", "path line kind value")

ALLOWED_RADIUS_PX = {8, 12, 9999}
ROUNDED_MAP = {"rounded-lg": 8, "rounded-xl": 12, "rounded-full": 9999}
SIDE = r"(?:t|b|l|r|tl|tr|bl|br|s|e)?"
HEX_RE = re.compile(r"#([0-9A-Fa-f]{3,8})\b")
RADIUS_RE = re.compile(r"border(?:-[a-z]+)?-radius\s*:\s*([^;}]+)")
VAR_USE_RE = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)")
VAR_DEF_RE = re.compile(r"(--[A-Za-z0-9_-]+)\s*:")
FONT_RE = re.compile(r"font-family\s*:\s*([^;}]+)")
TW_DYNAMIC_RE = re.compile(r"(?:bg|text|border|ring|from|via|to|fill|stroke|divide|outline)-\$\{")
TW_DYNAMIC_TAIL_RE = re.compile(r"\$\{[^}]+\}-(?:50|[1-9]00)\b")
TAILWIND_HUES = {"slate","gray","zinc","neutral","stone","red","orange","amber","yellow","lime","green",
                 "emerald","teal","cyan","sky","blue","indigo","violet","purple","fuchsia","pink","rose"}
COLOR_CLASS_RE = re.compile(
    r"\b(?:bg|text|border|ring|from|via|to|fill|stroke|divide|outline|decoration|placeholder|accent|caret)"
    r"-([a-z]{3,})(?:-(\d{2,3}))?\b")
ARB_FONT_RE = re.compile(r"\btext-\[(\d+)px\]")
ROUNDED_RE = re.compile(r"\brounded(" + SIDE + r")(-([a-z0-9]+))?\b")


def load_tokens(path: str = "brand/tokens.json") -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def allowed_hex(tokens: dict) -> set[str]:
    out = set()
    for value in tokens.get("color", {}).values():
        out.add(_norm_hex(value))
    for value in tokens.get("semantic", {}).values():
        if isinstance(value, str) and value.startswith("#"):
            out.add(_norm_hex(value))
    out.add("#00000000")
    return {h for h in out if h}


def _norm_hex(value: str) -> str:
    v = value.strip().lstrip("#").upper()
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) == 4:
        v = "".join(c * 2 for c in v)
    return "#" + v


def _iter_files(root: str, suffixes: tuple[str, ...]) -> list[str]:
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {"node_modules", ".git", "dist", "build", ".superpowers"}]
        for f in files:
            if f.endswith(suffixes):
                out.append(os.path.join(base, f))
    return out


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def audit_css(root: str, tokens: dict) -> list[Finding]:
    palette = allowed_hex(tokens)
    radius_ok = set(tokens.get("radius", {}).values()) or ALLOWED_RADIUS_PX
    css_files = _iter_files(root, (".css",))
    defined = set()
    for path in css_files:
        text = _read(path)
        defined.update(VAR_DEF_RE.findall(text))

    findings: list[Finding] = []
    for path in css_files:
        text = _read(path)
        for m in HEX_RE.finditer(text):
            h = _norm_hex(m.group(0))
            if h not in palette:
                findings.append(Finding(path, _line_of(text, m.start()), "hex-outside-palette", m.group(0)))
        for m in RADIUS_RE.finditer(text):
            for raw in re.split(r"[\s/]+", m.group(1).strip()):
                raw = raw.strip()
                if not raw or raw.startswith("var(") or raw in {"0", "0px", "inherit", "initial", "unset", "auto"}:
                    continue
                px = re.match(r"^([\d.]+)px$", raw)
                if not px or int(float(px.group(1))) not in radius_ok:
                    findings.append(Finding(path, _line_of(text, m.start()), "radius-not-allowed", raw))
        for m in VAR_USE_RE.finditer(text):
            if m.group(1) not in defined:
                findings.append(Finding(path, _line_of(text, m.start()), "undefined-css-var", m.group(1)))
        for m in FONT_RE.finditer(text):
            if "var(" not in m.group(1) and m.group(1).strip() not in {"inherit", "initial", "unset"}:
                findings.append(Finding(path, _line_of(text, m.start()), "font-not-allowed", m.group(1).strip()[:60]))
    return findings


def _tailwind_radius(root: str) -> dict:
    """Ambil borderRadius dari tailwind.config.js bila ada: nama -> px."""
    path = os.path.join(root, "tailwind.config.js")
    if not os.path.exists(path):
        return {}
    text = _read(path)
    block = re.search(r"borderRadius\s*:\s*\{([^}]*)\}", text)
    if not block:
        return {}
    out = {}
    for m in re.finditer(r"([A-Za-z0-9_-]+)\s*:\s*['\"](\d+)px['\"]", block.group(1)):
        out[m.group(1)] = int(m.group(2))
    return out


def audit_config(root: str, tokens: dict) -> list[Finding]:
    """Hex di tailwind.config.js harus berasal dari palet kanonik."""
    path = os.path.join(root, "tailwind.config.js")
    if not os.path.exists(path):
        return []
    text = _read(path)
    palette = allowed_hex(tokens)
    findings = []
    for m in HEX_RE.finditer(text):
        if _norm_hex(m.group(0)) not in palette:
            findings.append(Finding(path, _line_of(text, m.start()), "hex-outside-palette", m.group(0)))
    return findings


def audit_jsx(root: str, tokens: dict) -> list[Finding]:
    findings: list[Finding] = []
    ramp_hues = {name.rsplit("-", 1)[0] for name in tokens.get("color", {})}
    scale = set(tokens.get("type", {}).values())
    radius_ok = set(tokens.get("radius", {}).values()) or ALLOWED_RADIUS_PX
    allowed_sizes = {name.replace("rounded-", "") for name in ROUNDED_MAP}
    for name, px in _tailwind_radius(root).items():
        if px in radius_ok:
            allowed_sizes.add(name)
    for path in _iter_files(root, (".jsx", ".tsx", ".js")):
        text = _read(path)
        for m in re.finditer(r"`[^`]*`", text, re.S):
            chunk = m.group(0)
            if TW_DYNAMIC_RE.search(chunk) or TW_DYNAMIC_TAIL_RE.search(chunk):
                findings.append(Finding(path, _line_of(text, m.start()), "dynamic-tailwind-class", chunk.strip()[:60]))
        for m in COLOR_CLASS_RE.finditer(text):
            hue, step = m.group(1), m.group(2)
            if hue in TAILWIND_HUES:
                if hue not in ramp_hues:
                    findings.append(Finding(path, _line_of(text, m.start()), "hex-outside-palette", m.group(0)))
                elif step and f"{hue}-{step}" not in tokens["color"]:
                    findings.append(Finding(path, _line_of(text, m.start()), "hex-outside-palette", m.group(0)))
        for m in ARB_FONT_RE.finditer(text):
            if int(m.group(1)) not in scale:
                findings.append(Finding(path, _line_of(text, m.start()), "type-outside-scale", m.group(0)))
        for m in ROUNDED_RE.finditer(text):
            side, dash, size = m.group(1), m.group(2), m.group(3)
            name = "rounded" + (f"-{side}" if side else "") + (f"-{size}" if dash else "")
            if size is None and not side:
                findings.append(Finding(path, _line_of(text, m.start()), "radius-not-allowed", name))
                continue
            if size and size not in allowed_sizes and size not in {"none"}:
                findings.append(Finding(path, _line_of(text, m.start()), "radius-not-allowed", name))
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["css", "jsx", "config"], required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--tokens", default="brand/tokens.json")
    args = ap.parse_args()
    tokens = load_tokens(args.tokens)
    if args.mode == "css":
        findings = audit_css(args.root, tokens)
    elif args.mode == "jsx":
        findings = audit_jsx(args.root, tokens) + audit_config(args.root, tokens)
    else:
        findings = audit_config(args.root, tokens)
    for f in findings:
        rel = os.path.relpath(f.path).replace("\\", "/")
        print(f"{rel}:{f.line}: {f.kind}: {f.value}")
    print(f"\n{len(findings)} temuan ({args.mode})")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
