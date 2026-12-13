"""Normalisasi nilai CSS liar ke token kanonik (radius, warna, ukuran font).

    python3 tools/normalize_css.py --mode radius --root versi-murni [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import re

RADIUS_RE = re.compile(r"(border(?:-[a-z]+)?-radius\s*:\s*)([^;}]+)")
HEX_RE = re.compile(r"#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b")
FONT_SIZE_RE = re.compile(r"(font-size\s*:\s*)([\d.]+)px")
PILL_MIN = 99


class UnmappedColor(Exception):
    """Warna liar yang belum punya pemetaan: harus diputuskan manusia."""


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _write(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def map_radius(px, allowed: dict) -> int:
    """Nilai >= 99 atau persen dianggap pill; selain itu tetangga terdekat 8/12."""
    if isinstance(px, str) and px.endswith("%"):
        return allowed["full"]
    px = float(px)
    if px >= PILL_MIN:
        return allowed["full"]
    small, medium = allowed["sm"], allowed["md"]
    d_small, d_medium = abs(px - small), abs(px - medium)
    if d_small <= d_medium:
        return small
    return medium


def _norm(value: str) -> str:
    v = value.strip().lstrip("#").upper()
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    return "#" + v


BODY_CEILING = 16  # di bawah ini teks dianggap isi, di atasnya judul


def map_font_size(px: float, scale: list) -> int | None:
    """Perbaiki hanya bila selisih <= 1 px.

    Seri antara dua langkah diputus secara semantik: 15 px adalah teks isi (turun
    ke 14), 17 px adalah judul (naik ke 18). Karena itu seri di bawah 16 -> langkah
    kecil, di 16 ke atas -> langkah besar.
    """
    px = float(px)
    if px in scale:
        return int(px)
    near = [s for s in scale if abs(s - px) <= 1]
    if not near:
        return None
    if len(near) == 1:
        return int(near[0])
    return int(min(near) if px < BODY_CEILING else max(near))


def normalize_font_size(root: str, scale: list, dry_run: bool = True) -> list[tuple]:
    changes = []
    for path in _css_files(root):
        text = _read(path)

        def repl(m):
            px = float(m.group(2))
            new = map_font_size(px, scale)
            if new is None or new == px:
                return m.group(0)
            changes.append((os.path.relpath(path, root).replace("\\", "/"), f"{m.group(2)}px", f"{new}px"))
            return m.group(1) + f"{new}px"

        new_text = FONT_SIZE_RE.sub(repl, text)
        if new_text != text and not dry_run:
            _write(path, new_text)
    return changes


def map_color(hexv: str, mapping: dict) -> str:
    key = _norm(hexv)
    if key not in mapping:
        raise UnmappedColor(hexv)
    return mapping[key].upper()


def normalize_color(root: str, mapping: dict, palette: set, dry_run: bool = True) -> list[tuple]:
    changes = []
    for path in _css_files(root):
        text = _read(path)

        def repl(m):
            key = _norm(m.group(0))
            if key in palette:
                return m.group(0)
            if key not in mapping:
                raise UnmappedColor(m.group(0))
            changes.append((os.path.relpath(path, root).replace("\\", "/"), m.group(0), mapping[key].upper()))
            return mapping[key].upper()

        new_text = HEX_RE.sub(repl, text)
        if new_text != text and not dry_run:
            _write(path, new_text)
    return changes


def _css_files(root: str) -> list[str]:
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {"node_modules", "dist", "build", ".git"}]
        out += [os.path.join(base, f) for f in files if f.endswith(".css")]
    return sorted(out)


def normalize_radius(root: str, allowed: dict, dry_run: bool = True) -> list[tuple]:
    changes = []
    for path in _css_files(root):
        text = _read(path)
        def repl(m):
            decl, value = m.group(1), m.group(2)
            parts = re.split(r"(\s+/)", value) if "/" in value else [value]
            new_parts = []
            for part in parts:
                raw = part.strip()
                hit = re.match(r"^([\d.]+)(px|%)$", raw)
                if hit and not (hit.group(2) == "px" and float(hit.group(1)) == 0):
                    src_val = float(hit.group(1)) if hit.group(2) == "px" else raw
                    new = map_radius(src_val if hit.group(2) == "px" else raw, allowed)
                    if new != src_val:
                        changes.append((os.path.relpath(path, root).replace("\\", "/"), raw, f"{new}px"))
                        part = part.replace(raw, f"{new}px")
                new_parts.append(part)
            return decl + "".join(new_parts)
        new_text = RADIUS_RE.sub(repl, text)
        if new_text != text and not dry_run:
            _write(path, new_text)
    return changes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["radius", "color", "type"], required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--tokens", default="brand/tokens.json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    with open(args.tokens, encoding="utf-8") as fh:
        tokens = json.load(fh)
    if args.mode == "type":
        changes = normalize_font_size(args.root, sorted(tokens["type"].values()), dry_run=args.dry_run)
    elif args.mode == "color":
        with open("brand/color-map.json", encoding="utf-8") as fh:
            mapping = {k.upper(): v for k, v in json.load(fh).items()}
        palette = {_norm(v) for v in tokens["color"].values()}
        palette |= {_norm(v) for v in tokens["semantic"].values() if v.startswith("#")}
        changes = normalize_color(args.root, mapping, palette, dry_run=args.dry_run)
    else:
        changes = normalize_radius(args.root, tokens["radius"], dry_run=args.dry_run)
    for path, old, new in changes:
        print(f"{path}: {old} -> {new}")
    print(f"\n{len(changes)} perubahan")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
