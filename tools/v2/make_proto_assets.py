#!/usr/bin/env python3
"""Generate the v2 Laporte prototype assets.

Outputs
  data/v2/scenes/02-laporte.raw  320x240 background, raw RGB565 little-endian, row-major
  data/v2/bird.spr         bird flap animation: "SPR1", frames, w, h, then per frame
                           w*h pixels of (RGB565 LE, alpha) = 3 bytes each
  data/v2/scenes/02-laporte.png  the same background as a PNG, for previewing on a PC
  include/v2_scene.h       where the loops sit in the scene (chimney, window, sky band)
  include/v2_fonts.h       EB Garamond / Libre Franklin smooth fonts (TFT_eSPI .vlw) as PROGMEM

The background is the brief 02 painting from art/v2/02-laporte/ (imported with
tools/v2/import_art.py); if it is missing, a procedural placeholder is painted instead. Fonts: EB Garamond and Libre
Franklin, SIL Open Font Licence 1.1, from tools/v2/fonts/ (--fonts to override).

Needs Pillow.  python tools/v2/make_proto_assets.py
"""
import argparse, math, os, random, struct, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W, H = 320, 240

# The painting (brief 02), imported by tools/v2/import_art.py. Without it, a procedural
# placeholder is painted instead and the PLACEHOLDER_* anchors are used.
PAINTING = os.path.join(ROOT, "art", "v2", "02-laporte", "02-laporte_base.png")

# Scene anchors on the 320x240 screen (written to include/v2_scene.h)
PAINTING_ANCHORS = dict(
    chimney=(93, 114),            # x, y of the main cabin's chimney mouth
    window=(103, 129, 6, 5),      # x, y, w, h of the cabin window that glows
    sky=(140, 8, 180, 36),        # x, y, w, h where birds fly (clear evening sky)
    smoke=(76, 54, 40, 60),       # x, y, w, h region above the chimney
)
PLACEHOLDER_ANCHORS = dict(
    chimney=(124, 104), window=(86, 132, 10, 8), sky=(0, 32, 320, 48), smoke=(106, 44, 40, 60),
)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(stops, t):
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return lerp(c0, c1, (t - t0) / max(1e-6, t1 - t0))
    return stops[-1][1]


def ridge(rng, y0, amp, rough, step=4):
    pts, y = [], y0
    for x in range(-step, W + 2 * step, step):
        y += rng.uniform(-rough, rough)
        y = max(y0 - amp, min(y0 + amp, y))
        pts.append((x, y))
    return pts


def paint_scene(seed=1864):
    rng = random.Random(seed)
    img = Image.new("RGB", (W, H))
    px = img.load()
    sky = [(0.0, (22, 32, 62)), (0.35, (58, 70, 112)), (0.62, (176, 120, 120)),
           (0.80, (236, 160, 98)), (1.0, (248, 206, 140))]
    horizon = 100
    for y in range(H):
        c = grad(sky, min(1.0, y / horizon))
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(img, "RGBA")

    # low sun glow behind the range, right of centre
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(70, 0, -2):
        a = int(70 * (1 - r / 70) ** 1.6)
        gd.ellipse((230 - r, 92 - r, 230 + r, 92 + r), fill=(255, 214, 150, a))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"))
    d = ImageDraw.Draw(img, "RGBA")

    # thin dusk clouds
    for _ in range(9):
        cx, cy = rng.uniform(0, W), rng.uniform(14, 70)
        for k in range(10):
            ex, ey = cx + rng.uniform(-26, 26), cy + rng.uniform(-3, 3)
            rw, rh = rng.uniform(12, 30), rng.uniform(2, 4)
            d.ellipse((ex - rw, ey - rh, ex + rw, ey + rh), fill=(255, 196, 170, 26))

    # far Front Range, then nearer hogback, both hazy
    far = ridge(rng, 86, 12, 5)
    d.polygon(far + [(W + 8, H), (-8, H)], fill=(92, 98, 140))
    near = ridge(rng, 104, 7, 3, 6)
    d.polygon(near + [(W + 8, H), (-8, H)], fill=(66, 70, 96))

    # valley floor
    for y in range(112, H):
        t = (y - 112) / (H - 112)
        c = grad([(0, (104, 108, 78)), (0.5, (78, 86, 56)), (1, (46, 54, 36))], t)
        d.line((0, y, W, y), fill=c)

    # river: a meander reflecting the sky
    for y in range(148, 176):
        t = (y - 148) / 28
        cx = 160 + 70 * math.sin(t * 2.6 + 0.4)
        half = 60 + 30 * math.sin(t * 3.1)
        c = lerp((230, 170, 120), (110, 120, 150), t)
        d.line((cx - half - 120, y, cx + half + 40, y), fill=c + (210,))
    for _ in range(140):  # glints
        x, y = rng.uniform(20, 300), rng.uniform(149, 175)
        d.line((x, y, x + rng.uniform(2, 6), y), fill=(255, 224, 180, 90))

    # cottonwoods along the river
    def tree(x, y, s):
        d.line((x, y, x, y - 10 * s), fill=(40, 34, 28), width=max(1, int(2 * s)))
        for _ in range(int(26 * s)):
            ox, oy = rng.gauss(0, 7 * s), rng.gauss(-16 * s, 6 * s)
            r = rng.uniform(3, 6) * s
            g = rng.randint(0, 22)
            d.ellipse((x + ox - r, y + oy - r, x + ox + r, y + oy + r),
                      fill=(44 + g, 62 + g, 38 + g // 2, 235))
        for _ in range(int(8 * s)):  # warm rim light from the sunset
            ox, oy = rng.gauss(4 * s, 5 * s), rng.gauss(-20 * s, 5 * s)
            r = rng.uniform(1.5, 3) * s
            d.ellipse((x + ox - r, y + oy - r, x + ox + r, y + oy + r), fill=(170, 130, 70, 90))
    for (x, y, s) in [(20, 150, 1.3), (44, 146, 1.0), (196, 146, 1.1), (226, 150, 1.5),
                      (262, 144, 1.0), (292, 150, 1.25), (168, 142, 0.8)]:
        tree(x, y, s)

    # Janis's log store: walls, logs, roof, door, window, chimney
    x0, y0, x1, y1 = 70, 124, 140, 158
    d.rectangle((x0, y0, x1, y1), fill=(96, 70, 48))
    for yy in range(y0 + 3, y1, 4):
        d.line((x0, yy, x1, yy), fill=(70, 50, 34))
    d.polygon([(x0 - 6, y0 + 1), (105, 106), (x1 + 6, y0 + 1)], fill=(58, 46, 40))
    d.line((x0 - 6, y0 + 1, 105, 106), fill=(150, 110, 80))
    d.rectangle((118, 104, 128, 118), fill=(84, 70, 64))          # chimney
    d.rectangle((116, 102, 130, 105), fill=(70, 58, 54))
    d.rectangle((108, 140, 117, y1), fill=(44, 32, 24))           # door
    wx, wy, ww, wh = PLACEHOLDER_ANCHORS["window"]
    d.rectangle((wx, wy, wx + ww - 1, wy + wh - 1), fill=(150, 104, 52))
    d.line((wx + ww // 2, wy, wx + ww // 2, wy + wh - 1), fill=(60, 44, 30))
    d.rectangle((x0 - 2, y1, x1 + 2, y1 + 2), fill=(52, 44, 30))  # base / shadow

    # fence and a wagon silhouette
    for x in range(150, 196, 6):
        d.line((x, 152, x, 160), fill=(54, 42, 32))
    d.line((150, 154, 196, 154), fill=(64, 50, 36))
    d.rectangle((24, 160, 50, 166), fill=(70, 54, 40))
    d.chord((22, 150, 52, 170), 180, 360, fill=(208, 196, 170))
    for cx in (28, 46):
        d.ellipse((cx - 4, 164, cx + 4, 172), outline=(40, 32, 24))

    # grass texture in the foreground
    for _ in range(1600):
        x, y = rng.uniform(0, W), rng.uniform(170, H)
        h = rng.uniform(2, 6) * (0.5 + (y - 170) / 70)
        g = rng.randint(-14, 14)
        d.line((x, y, x + rng.uniform(-1, 1), y - h), fill=(72 + g, 84 + g, 50 + g, 150))

    img = img.filter(ImageFilter.GaussianBlur(0.6))
    # paper-like noise so flat areas don't band on a 16-bit panel
    px = img.load()
    for y in range(H):
        for x in range(W):
            n = rng.randint(-3, 3)
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return img


def rgb565(c):
    r, g, b = c[:3]
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def write_raw(img, path):
    px = img.load()
    with open(path, "wb") as f:
        for y in range(H):
            f.write(b"".join(struct.pack("<H", rgb565(px[x, y])) for x in range(W)))


def write_bird(path, w=14, h=8, frames=6):
    """A distant bird in silhouette, wings flapping, drawn at 4x and reduced (anti-aliased)."""
    with open(path, "wb") as f:
        f.write(b"SPR1" + bytes([frames, w, h]))
        for i in range(frames):
            s = 4
            big = Image.new("L", (w * s, h * s), 0)
            bd = ImageDraw.Draw(big)
            lift = math.sin(i / frames * 2 * math.pi)  # -1..1
            cx, cy = w * s / 2, h * s * 0.55
            tip = cy - lift * h * s * 0.42
            mid = cy - lift * h * s * 0.10 - 2
            bd.line([(2, tip), (cx * 0.55, mid), (cx, cy)], fill=255, width=5)
            bd.line([(w * s - 2, tip), (cx * 1.45, mid), (cx, cy)], fill=255, width=5)
            bd.ellipse((cx - 5, cy - 3, cx + 5, cy + 4), fill=255)
            a = big.resize((w, h), Image.LANCZOS).load()
            col = struct.pack("<H", rgb565((34, 28, 36)))
            for y in range(h):
                for x in range(w):
                    f.write(col + bytes([a[x, y]]))


# --- TFT_eSPI smooth font (.vlw) -------------------------------------------
GLYPHS = [chr(c) for c in range(32, 127)] + list("\u2018\u2019\u201c\u201d\u2013\u2014\u2026\u00b7")


def vlw_bytes(ttf, size, weight=None, tracking=0):
    """One TFT_eSPI .vlw font. weight sets a variable font's wght axis; tracking adds
    letter-spacing (px) to every advance, for the spaced-capital labels."""
    font = ImageFont.truetype(ttf, size)
    if weight is not None:
        font.set_variation_by_axes([weight])
    ascent, descent = font.getmetrics()
    metrics, bitmaps = [], []
    for ch in GLYPHS:
        adv = int(round(font.getlength(ch))) + tracking
        l, t, r, b = font.getbbox(ch, anchor="ls")
        w, h = max(0, r - l), max(0, b - t)
        if w and h:
            im = Image.new("L", (w, h), 0)
            ImageDraw.Draw(im).text((-l, -t), ch, font=font, fill=255, anchor="ls")
            bitmaps.append(im.tobytes())
        else:
            w = h = 0
            bitmaps.append(b"")
        metrics.append((ord(ch), h, w, adv, -t, l))
    out = struct.pack(">6i", len(GLYPHS), 11, size, 0, ascent, descent)
    for (u, h, w, adv, dy, dx) in metrics:
        out += struct.pack(">7i", u, h, w, adv, dy, dx, 0)
    return out + b"".join(bitmaps)


# Approved v2 direction (docs/v2-design.md section 3): EB Garamond for titles and
# quotes, Libre Franklin for text and spaced-capital labels. Sizes are device px,
# half of the 2x design canvas.
FONTS = [
    # name,         file,                          size, weight, tracking
    ("FONT_TITLE", "EBGaramond[wght].ttf",          23, 500, 0),
    ("FONT_QUOTE", "EBGaramond-Italic[wght].ttf",   17, 400, 0),
    ("FONT_BODY",  "LibreFranklin[wght].ttf",       12, 400, 0),
    ("FONT_LABEL", "LibreFranklin[wght].ttf",       10, 600, 2),
]


def write_fonts(path, fontdir):
    with open(path, "w", newline="\n") as f:
        f.write("// Generated by tools/v2/make_proto_assets.py - do not edit.\n")
        f.write("// EB Garamond and Libre Franklin (SIL Open Font Licence 1.1, see tools/v2/fonts/)\n")
        f.write("// as TFT_eSPI smooth fonts.\n#pragma once\n#include <pgmspace.h>\n\n")
        for name, file, size, weight, tracking in FONTS:
            data = vlw_bytes(os.path.join(fontdir, file), size, weight, tracking)
            f.write(f"// {file} wght {weight} at {size}px, tracking {tracking}, {len(data)} bytes\n")
            f.write(f"const uint8_t {name}[] PROGMEM = {{\n")
            for i in range(0, len(data), 24):
                f.write("  " + ",".join(str(x) for x in data[i:i + 24]) + ",\n")
            f.write("};\n\n")


def write_scene_header(path, an):
    with open(path, "w", newline="\n") as f:
        f.write("// Generated by tools/v2/make_proto_assets.py - do not edit.\n#pragma once\n\n")
        f.write("#define V2_CHIMNEY_X {}\n#define V2_CHIMNEY_Y {}\n".format(*an["chimney"]))
        f.write("#define V2_WINDOW_X {}\n#define V2_WINDOW_Y {}\n#define V2_WINDOW_W {}\n#define V2_WINDOW_H {}\n".format(*an["window"]))
        f.write("#define V2_SKY_X {}\n#define V2_SKY_Y {}\n#define V2_SKY_W {}\n#define V2_SKY_H {}\n".format(*an["sky"]))
        f.write("#define V2_SMOKE_X {}\n#define V2_SMOKE_Y {}\n#define V2_SMOKE_W {}\n#define V2_SMOKE_H {}\n".format(*an["smoke"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", default=os.path.join(ROOT, "tools", "v2", "fonts"),
                    help="folder holding the EB Garamond and Libre Franklin .ttf files")
    a = ap.parse_args()
    out = os.path.join(ROOT, "data", "v2")
    os.makedirs(out, exist_ok=True)
    scenes = os.path.join(out, "scenes")
    os.makedirs(scenes, exist_ok=True)
    if os.path.exists(PAINTING):
        anchors, what = PAINTING_ANCHORS, "painting (art/v2/02-laporte)"
        img = Image.open(PAINTING).convert("RGB").resize((W, H), Image.LANCZOS)
    else:
        anchors, what = PLACEHOLDER_ANCHORS, "procedural placeholder (no painting imported)"
        img = paint_scene()
    img.save(os.path.join(scenes, "02-laporte.png"))
    write_raw(img, os.path.join(scenes, "02-laporte.raw"))
    write_bird(os.path.join(out, "bird.spr"))
    write_scene_header(os.path.join(ROOT, "include", "v2_scene.h"), anchors)
    write_fonts(os.path.join(ROOT, "include", "v2_fonts.h"), a.fonts)
    print(f"background: {what}")
    print("wrote data/v2/scenes/02-laporte.raw/.png, data/v2/bird.spr, include/v2_scene.h, include/v2_fonts.h")


if __name__ == "__main__":
    sys.exit(main())
