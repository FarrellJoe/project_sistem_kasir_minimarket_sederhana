"""Normalisasi nilai CSS liar ke token kanonik (radius, warna, ukuran font).

    python3 tools/normalize_css.py --mode radius --root versi-murni [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import re

RADIUS_RE = re.compile(r"(border(?:-[a-z]+)?-radius\s*:\s*)([^;}]+)")
PILL_MIN = 99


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
    ap.add_argument("--mode", choices=["radius"], required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--tokens", default="brand/tokens.json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    with open(args.tokens, encoding="utf-8") as fh:
        tokens = json.load(fh)
    changes = normalize_radius(args.root, tokens["radius"], dry_run=args.dry_run)
    for path, old, new in changes:
        print(f"{path}: {old} -> {new}")
    print(f"\n{len(changes)} perubahan")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
