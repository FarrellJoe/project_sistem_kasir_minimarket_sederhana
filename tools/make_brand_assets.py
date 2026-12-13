"""Hasilkan aset logo kanonik dari PNG sumber (potong ke bbox alpha).

    python3 tools/make_brand_assets.py --out brand \
        --copy-to versi-murni/assets/img versi-lanjutan/public/brand
"""
from __future__ import annotations

import argparse
import os
import shutil

from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_SYMBOL = os.path.join(REPO, "versi-murni/assets/img/Brahamart_keranjang-removebg-preview.png")
SRC_LOCKUP = os.path.join(REPO, "versi-murni/assets/img/Brahamart Logo Transparant Background.png")
SCALES = {"logo-symbol@1x.png": 32, "logo-symbol@2x.png": 64, "logo-symbol@3x.png": 96}


def _tight(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    box = im.split()[-1].getbbox()
    return im.crop(box) if box else im


def _square(im: Image.Image) -> Image.Image:
    """Pad transparan ke persegi; aspek asli dipertahankan."""
    side = max(im.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(im, ((side - im.size[0]) // 2, (side - im.size[1]) // 2))
    return canvas


def build(outdir: str) -> dict:
    os.makedirs(outdir, exist_ok=True)
    made: dict[str, int] = {}

    symbol = _square(_tight(Image.open(SRC_SYMBOL)))
    for name, size in SCALES.items():
        path = os.path.join(outdir, name)
        symbol.resize((size, size), Image.LANCZOS).save(path, "PNG", optimize=True)
        made[name] = os.path.getsize(path)

    lockup = _tight(Image.open(SRC_LOCKUP))
    lock_path = os.path.join(outdir, "logo-lockup.png")
    lockup.save(lock_path, "PNG", optimize=True)
    made["logo-lockup.png"] = os.path.getsize(lock_path)
    return made


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--copy-to", nargs="*", default=[])
    args = ap.parse_args()
    made = build(args.out)
    for name, size in sorted(made.items()):
        print(f"{name}\t{size} bytes")
    for dest in args.copy_to:
        os.makedirs(dest, exist_ok=True)
        for name in made:
            shutil.copy2(os.path.join(args.out, name), os.path.join(dest, name))
        print(f"disalin ke {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
