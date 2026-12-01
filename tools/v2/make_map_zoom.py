"""Make the journey map's zoom levels for the v2 game.

The 1x map is the scene file data/v2/scenes/20-trail-map.raw (320x240), made by
import_art.py. This writes the 2x and 4x levels from the accepted 1280x960 base:

  data/v2/map/z2.raw   640x480  RGB565 little-endian, row-major (SD: /v2/map/)
  data/v2/map/z4.raw  1280x960  RGB565 little-endian, row-major

The game reads a 320x240 window out of the level it is showing, one row at a time.

Usage: python tools/v2/make_map_zoom.py [path/to/20-trail-map_base.png]
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_SRC = os.path.join(ROOT, "art", "v2", "20-trail-map", "20-trail-map_base.png")
OUT = os.path.join(ROOT, "data", "v2", "map")


def rgb565_le(img):
    a = np.asarray(img.convert("RGB"), dtype=np.uint16)
    v = ((a[..., 0] >> 3) << 11) | ((a[..., 1] >> 2) << 5) | (a[..., 2] >> 3)
    return v.astype("<u2").tobytes()


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SRC
    base = Image.open(src).convert("RGB")
    if base.size != (1280, 960):
        sys.exit(f"expected a 1280x960 map, got {base.size[0]}x{base.size[1]}")
    os.makedirs(OUT, exist_ok=True)
    for z in (2, 4):
        img = base if z == 4 else base.resize((320 * z, 240 * z), Image.LANCZOS)
        path = os.path.join(OUT, f"z{z}.raw")
        with open(path, "wb") as f:
            f.write(rgb565_le(img))
        print(f"{path}: {img.size[0]}x{img.size[1]}, {os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
