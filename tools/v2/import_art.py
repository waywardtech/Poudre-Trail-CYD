#!/usr/bin/env python3
"""Import an art delivery (docs/v2-art-brief.pdf, pages 6-7) into the repo.

    python tools/v2/import_art.py <unzipped delivery>/poudre-trail-v2-art --round r2

For each brief (01-20, and the expansion's 21-65) it checks the delivery against the
brief, then:

  art/v2/NN-slug/NN-slug_base.png    the 1280x960 painting (kept in the repo)
  art/v2/NN-slug/NN-slug_thumb.jpg   the artist's thumbnail
  art/v2/NN-slug/NN-slug_loops.csv   the artist's loop table
  art/v2/NN-slug/loops/              the loop frames, full canvas, as delivered
  data/v2/scenes/NN-slug.raw         320x240 RGB565 little-endian, row-major (SD: /v2/scenes/)
  data/v2/scenes/NN-slug.png         the same 320x240 image, for checking on a PC
  data/v2/loops/NN-slug.lps          the loops at device scale, for the board (SD: /v2/loops/)
  data/v2/scenes/NN-slug+ID.raw      the painting with optional layer ID over it, as its own scene
  data/v2/zoom/z2/NN-slug.raw        640x480 and 1280x960 copies of each scene file above, in
  data/v2/zoom/z4/NN-slug.raw        160 px stripes, for the art view's zoom (SD: /v2/zoom/; not in git)
  art/v2/IMPORT-<round>.md           what passed, what was held back and why

Loops must be 4 to 12 full-canvas RGBA frames each. Layers are held for a visual review. The device files the
artist may include under device/ are never used: this script makes the device files,
so their format always matches the firmware. PSD/ORA masters stay out of the repo
(shared drive). Needs Pillow and numpy.
"""
import argparse, glob, os, re, shutil, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "v2", "art_brief"))
from make_art_brief import ASSETS  # noqa: E402  (brief number -> slug, v1 file, loops, layers)

W, H = 320, 240
MASTER = (1280, 960)


def all_assets():
    """The first commission (01-20) and the expansion (21-65), as num -> (slug, v1, loops, layers)."""
    import json
    assets = dict(ASSETS)
    for b in json.load(open(os.path.join(ROOT, "tools", "v2", "art_brief", "briefs-expansion.json"), encoding="utf-8")):
        assets[b["num"]] = (b["slug"], None, list(b.get("loop_ids") or []), list(b.get("layers") or []))
    return assets


def rgb565_le(img):
    a = np.asarray(img.convert("RGB")).astype(np.uint16)
    v = ((a[..., 0] & 0xF8) << 8) | ((a[..., 1] & 0xFC) << 3) | (a[..., 2] >> 3)
    return v.astype("<u2").tobytes()


# Headroom. The scene screen draws the place, the date and the Supplies/Map buttons
# over the top 45 rows, so a face higher than that sits under them. These portraits
# were painted with the head near the top; the device copy moves the painting down
# so the head starts at HEAD_TARGET, stretches and softens the background above the
# head to fill the gap (it sits under the dark top band), and loses the same number
# of rows at the bottom, under the title. Value: where the head starts now, in device
# rows. The masters in art/v2 are not changed.
HEAD_TOP = {"03-janis": 28, "05-willow": 27, "07-friday": 22,
            "09-virginia": 13, "11-mason": 12, "13-ames": 12,
            # The standing man at the packhorse. When the loop converter is written,
            # it must move this painting's loop frames down by the same shift.
            "21-p-canyon-fall": 38}
HEAD_TARGET = 42


def add_headroom(img, head):
    from PIL import ImageFilter
    w, h = img.size
    k = h // H                                   # master rows per device row
    shift = max(0, HEAD_TARGET - head) * k
    if not shift:
        return img
    band = max(4, head - 6) * k                  # background rows above the head
    top = img.crop((0, 0, w, band)).resize((w, band + shift), Image.BICUBIC)
    top = top.filter(ImageFilter.GaussianBlur(2 + shift / 40))
    out = Image.new("RGB", (w, h))
    out.paste(img.crop((0, band, w, h - shift)), (0, band + shift))
    out.paste(top, (0, 0))
    j = 6 * k                                    # blend the join over 6 device rows
    sharp = img.crop((0, band - j, w, band))
    out.paste(Image.composite(sharp, top.crop((0, band + shift - j, w, band + shift)),
                              Image.linear_gradient("L").resize((w, j))), (0, band + shift - j))
    return out


def master_image(base, asset=""):
    """The master as the game frames it: with headroom added where the painting needs it."""
    img = base.convert("RGB")
    if asset in HEAD_TOP:
        img = add_headroom(img, HEAD_TOP[asset])
    return img


def device_image(base, asset=""):
    return master_image(base, asset).resize((W, H), Image.LANCZOS)


# The art view hides the text and zooms into the painting: it reads a 320x240 window
# out of a 2x (640x480) or 4x (1280x960) copy of the scene. The copy is stored in
# vertical stripes ZOOM_STRIPE px wide, each stripe top to bottom, RGB565
# little-endian, so the rows of a window under one stripe are one read from the card,
# not one read per row.
ZOOMS = {"z2": (2 * W, 2 * H), "z4": MASTER}
ZOOM_STRIPE = 160      # must match the firmware


def write_zoom(name, img):
    """Write the zoom copies of one scene file. `img` is the framed master (master_image)."""
    for z, size in ZOOMS.items():
        d = os.path.join(ROOT, "data", "v2", "zoom", z)
        os.makedirs(d, exist_ok=True)
        out = img if img.size == size else img.resize(size, Image.LANCZOS)
        px = np.frombuffer(rgb565_le(out), dtype="<u2").reshape(size[1], size[0])
        with open(os.path.join(d, f"{name}.raw"), "wb") as f:
            for x in range(0, size[0], ZOOM_STRIPE):
                f.write(np.ascontiguousarray(px[:, x:x + ZOOM_STRIPE]).tobytes())


def headroom_shift(asset):
    """(shift, band) in master rows for a painting in HEAD_TOP, else (0, 0)."""
    if asset not in HEAD_TOP:
        return 0, 0
    head, k = HEAD_TOP[asset], MASTER[1] // H
    return max(0, HEAD_TARGET - head) * k, max(4, head - 6) * k


# --- Loops -------------------------------------------------------------------
# The board plays each loop from RAM: a small box at device scale and, for every
# frame, each pixel's colour and alpha. File data/v2/loops/NN-slug.lps (SD:
# /v2/loops/), little-endian:
#   "LPS1", u8 loop count, then per loop:
#   u16 x, y, w, h (device px), u8 frames, u8 fps, u8 mode, u8 0,
#   then frames * w * h * 3 bytes: RGB565 low byte, high byte, alpha (straight).
# mode: 0 loop, 1 pingpong, 2 random, and for a single frame the game moves itself:
# 3 code-sway (rocks a few pixels side to side; the box is padded by SWAY_PAD on
# each side) and 4 code-flicker (its strength wavers). code-drift needs a path the
# brief doesn't give, so it is written as a still frame.
LOOP_MODES = {"loop": 0, "pingpong": 1, "random": 2, "code-sway": 3, "code-flicker": 4}
SWAY_PAD = 2


def device_entry(frames, a, fps, mode, pad=0):
    """One LPS entry from full-canvas RGBA frames: (bytes, (x, y, w, h)) or (None, why)."""
    shift, band = headroom_shift(a)
    k = MASTER[0] // W
    alpha = np.zeros((MASTER[1], MASTER[0]), bool)
    for fr in frames:
        alpha |= np.asarray(fr)[:, :, 3] > 0
    ys, xs = np.nonzero(alpha)
    if not len(xs):
        return None, "every frame is empty"
    if shift and ys.min() < band:
        return None, "reaches into the headroom band"
    # The device box: the frames' union, in device pixels, after the headroom shift.
    x0, x1 = xs.min() // k, -(-(xs.max() + 1) // k)
    y0, y1 = (ys.min() + shift) // k, min(H, -(-(ys.max() + 1 + shift) // k))
    w, h = x1 - x0, y1 - y0
    data = bytearray()
    for fr in frames:
        if shift:
            moved = Image.new("RGBA", MASTER, (0, 0, 0, 0))
            moved.paste(fr.crop((0, 0, MASTER[0], MASTER[1] - shift)), (0, shift))
            fr = moved
        # Resize with premultiplied alpha, so edges don't pick up the black of the
        # transparent pixels around them.
        dev = fr.crop((x0 * k, y0 * k, x1 * k, y1 * k)).convert("RGBa") \
                .resize((w, h), Image.LANCZOS).convert("RGBA")
        px = np.asarray(dev).astype(np.uint16)
        if pad:                                   # room to sway, transparent
            px = np.pad(px, ((0, 0), (pad, pad), (0, 0)))
        c = ((px[..., 0] & 0xF8) << 8) | ((px[..., 1] & 0xFC) << 3) | (px[..., 2] >> 3)
        c[px[..., 3] == 0] = 0
        rec = np.zeros(px.shape[:2] + (3,), np.uint8)
        rec[..., 0], rec[..., 1], rec[..., 2] = c & 0xFF, c >> 8, px[..., 3]
        data += rec.tobytes()
    if pad:
        x0, w = x0 - pad, w + 2 * pad
        if x0 < 0 or x0 + w > W:
            return None, "no room to sway at the edge of the screen"
    head = np.array([x0, y0, w, h], "<u2").tobytes() + bytes([len(frames), fps, mode, 0])
    return head + bytes(data), (x0, y0, w, h)


def read_loop_table(path):
    rows = {}
    if os.path.exists(path):
        import csv
        for r in csv.DictReader(open(path, encoding="utf-8-sig")):
            rows[r["loop"].strip()] = r
    return rows


def convert_loops(frames_dir, a, loops, table):
    """Device loops from the full-canvas RGBA frames in frames_dir. Returns (bytes, notes)."""
    out, notes = [], []
    for lp in loops:
        files = sorted(f for f in os.listdir(frames_dir)
                       if re.fullmatch(re.escape(f"{a}_loop-{lp}_f") + r"\d\d\.png", f))
        if not files:
            continue
        frames = [Image.open(os.path.join(frames_dir, f)).convert("RGBA") for f in files]
        row = table.get(lp, {})
        fps = max(1, min(30, int(float(row.get("fps") or 8))))
        mode = (row.get("mode") or "loop").strip()
        if mode not in LOOP_MODES:
            notes.append(f"loop `{lp}`: mode `{mode}` played as a still frame")
            mode = "loop"
        if mode.startswith("code-"):
            frames = frames[:1]
        entry, box = device_entry(frames, a, fps, LOOP_MODES[mode], SWAY_PAD if mode == "code-sway" else 0)
        if not entry:
            notes.append(f"loop `{lp}`: {box}; not converted")
            continue
        out.append(entry)
        x0, y0, w, h = box
        notes.append(f"loop `{lp}`: {len(frames)} frame(s) at {fps} fps, {mode}, {w}x{h} at {x0},{y0}")
    if not out:
        return None, notes
    return b"LPS1" + bytes([len(out)]) + b"".join(out), notes


def write_loops(a, loops, frames_dir, table):
    """Write data/v2/loops/<a>.lps (or remove a stale one). Returns notes."""
    d = os.path.join(ROOT, "data", "v2", "loops")
    os.makedirs(d, exist_ok=True)
    blob, notes = convert_loops(frames_dir, a, loops, table)
    path = os.path.join(d, f"{a}.lps")
    if blob:
        open(path, "wb").write(blob)
    elif os.path.exists(path):
        os.remove(path)
    return notes


# The splash is built into the firmware (it must show with no card), by
# tools/v2/make_splash.py from art/v2/65-splash; nothing goes on the card for it.
FIRMWARE_ONLY = {"65-splash"}


def write_device(a):
    """Make the card files for one painting from art/v2/<a>: the scene, its loops and
    its layers. Returns notes for the report."""
    src = os.path.join(ROOT, "art", "v2", a)
    if a in FIRMWARE_ONLY:
        return ["built into the firmware by tools/v2/make_splash.py; nothing for the card"]
    scenes = os.path.join(ROOT, "data", "v2", "scenes")
    os.makedirs(scenes, exist_ok=True)
    framed = master_image(Image.open(os.path.join(src, f"{a}_base.png")), a)
    write_zoom(a, framed)
    dev = framed.resize((W, H), Image.LANCZOS)
    with open(os.path.join(scenes, f"{a}.raw"), "wb") as f:
        f.write(rgb565_le(dev))
    dev.save(os.path.join(scenes, f"{a}.png"))
    fdir, ldir = os.path.join(src, "loops"), os.path.join(src, "layers")
    have = {re.sub(r"_f\d\d\.png$", "", f).split("_loop-")[1] for f in os.listdir(fdir)} \
        if os.path.isdir(fdir) else set()
    brief = next((v[2] for n, v in all_assets().items() if f"{n}-{v[0]}" == a), [])
    loops = [lp for lp in brief if lp in have] + sorted(have - set(brief))   # the brief's order
    notes = write_loops(a, loops, fdir, read_loop_table(os.path.join(src, f"{a}_loops.csv"))) \
        if loops else write_loops(a, [], src, {})
    # Each optional layer becomes a scene of its own: the painting with the layer
    # over it, at the master size, then made into a device copy like the base. The
    # board streams it from the card like any scene, so a layer costs no memory.
    # An event asks for it as "v2:SLUG+ID|FALLBACK" (the file is SLUG+ID.raw).
    for f in glob.glob(os.path.join(scenes, f"{a}+*")) +             glob.glob(os.path.join(ROOT, "data", "v2", "zoom", "z*", f"{a}+*")):
        os.remove(f)
    if os.path.isdir(ldir):
        base = Image.open(os.path.join(src, f"{a}_base.png")).convert("RGBA")
        for f in sorted(os.listdir(ldir)):
            if not f.endswith(".png"):
                continue
            ly = f[len(a) + 7:-4]
            img = base.copy()
            img.alpha_composite(Image.open(os.path.join(ldir, f)).convert("RGBA"))
            framed = master_image(img, a)
            write_zoom(f"{a}+{ly}", framed)
            dev = framed.resize((W, H), Image.LANCZOS)
            with open(os.path.join(scenes, f"{a}+{ly}.raw"), "wb") as out:
                out.write(rgb565_le(dev))
            dev.save(os.path.join(scenes, f"{a}+{ly}.png"))
            notes.append(f"layer `{ly}`: scene {a}+{ly}.raw")
    return notes


def rebuild_device():
    """Remake data/v2/scenes, loops and layers from the masters in art/v2."""
    for a in sorted(os.listdir(os.path.join(ROOT, "art", "v2"))):
        if not os.path.exists(os.path.join(ROOT, "art", "v2", a, f"{a}_base.png")):
            continue
        notes = write_device(a)
        print(f"{a}{' (headroom)' if a in HEAD_TOP else ''}" + "".join(f"\n  {n}" for n in notes))


# Moving parts the brief lists that the game draws in code, so no frames are delivered.
DRAWN_BY_GAME = {"24-p-cache": {"snow"}}


def check_asset(src, num, slug, loops, layers):
    """Returns (problems, loops_ok, layers_ok, notes)."""
    a = f"{num}-{slug}"
    ex = os.path.join(src, "exports", a)
    problems, notes = [], []
    if not os.path.isdir(ex):
        return [f"no exports/{a}/ folder"], [], [], notes
    files = set(os.listdir(ex))
    base = os.path.join(ex, f"{a}_base.png")
    if f"{a}_base.png" not in files:
        problems.append(f"missing {a}_base.png")
    else:
        im = Image.open(base)
        if im.size != MASTER:
            problems.append(f"base is {im.size[0]}x{im.size[1]}, brief asks 1280x960")
    loops_ok, layers_ok = [], []
    table = read_loop_table(os.path.join(ex, f"{a}_loops.csv"))
    for lp in loops:
        frames = sorted(f for f in files if re.fullmatch(re.escape(f"{a}_loop-{lp}_f") + r"\d\d\.png", f))
        if not frames:
            if lp not in DRAWN_BY_GAME.get(a, ()):
                notes.append(f"loop `{lp}`: not delivered")
            continue
        sizes = {Image.open(os.path.join(ex, f)).size for f in frames}
        single = (table.get(lp, {}).get("mode") or "").strip().startswith("code-")
        if (len(frames) < 4 or len(frames) > 12) and not (single and len(frames) == 1):
            notes.append(f"loop `{lp}`: {len(frames)} frame(s), brief asks 4 to 12")
        elif sizes != {MASTER}:
            notes.append(f"loop `{lp}`: frames are {sorted(sizes)}, brief asks full 1280x960 canvas")
        else:
            loops_ok.append(lp)
    for ly in layers:
        if f"{a}_layer-{ly}.png" in files:
            layers_ok.append(ly)
        else:
            notes.append(f"layer `{ly}`: not delivered")
    for extra in sorted(files):
        m = re.fullmatch(re.escape(a) + r"_loop-(.+)_f\d\d\.png", extra)
        if m and m.group(1) not in loops:
            notes.append(f"loop `{m.group(1)}`: not in the brief")
    if loops and f"{a}_loops.csv" not in files:
        problems.append(f"missing {a}_loops.csv")
    masters = [f for f in os.listdir(os.path.join(src, "masters")) if f.startswith(a + ".")] \
        if os.path.isdir(os.path.join(src, "masters")) else []
    if not any(f.endswith(".psd") for f in masters):
        notes.append("no PSD master")
    return problems, loops_ok, layers_ok, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("delivery", nargs="?", help="the unzipped poudre-trail-v2-art folder")
    ap.add_argument("--round", help="delivery round, e.g. r2 (names the report)")
    ap.add_argument("--only", help="comma-separated brief numbers to import, e.g. 02,20")
    ap.add_argument("--rebuild-device", action="store_true",
                    help="only remake data/v2/scenes from the masters in art/v2")
    args = ap.parse_args()
    if args.rebuild_device:
        rebuild_device()
        return 0
    if not args.delivery or not args.round:
        ap.error("a delivery folder and --round are needed")
    src = args.delivery
    only = set(args.only.split(",")) if args.only else None
    art = os.path.join(ROOT, "art", "v2")
    scenes = os.path.join(ROOT, "data", "v2", "scenes")
    for d in (art, scenes):
        os.makedirs(d, exist_ok=True)

    lines = [f"# Art import, round {args.round}", "",
             f"Imported with `tools/v2/import_art.py` from `{os.path.basename(os.path.normpath(src))}`.", "",
             "| Brief | Painting | Held back |", "|---|---|---|"]
    failed = 0
    for num, (slug, _v1, loops, layers) in sorted(all_assets().items()):
        if only and num not in only:
            continue
        a = f"{num}-{slug}"
        problems, loops_ok, layers_ok, notes = check_asset(src, num, slug, loops, layers)
        ex = os.path.join(src, "exports", a)
        if problems:
            failed += 1
            lines.append(f"| {a} | not imported: {'; '.join(problems)} | {'<br>'.join(notes) or '-'} |")
            print(f"{a}: NOT IMPORTED - {'; '.join(problems)}")
            continue
        dst = os.path.join(art, a)
        os.makedirs(dst, exist_ok=True)
        shutil.copyfile(os.path.join(ex, f"{a}_base.png"), os.path.join(dst, f"{a}_base.png"))
        for f, d in ((os.path.join(src, "thumbnails", f"{a}_thumb.jpg"), f"{a}_thumb.jpg"),
                     (os.path.join(ex, f"{a}_loops.csv"), f"{a}_loops.csv")):
            if os.path.exists(f):
                shutil.copyfile(f, os.path.join(dst, d))
        # Keep the loop frames and layers with the master, then make the device files.
        fdir, ldir = os.path.join(dst, "loops"), os.path.join(dst, "layers")
        for d in (fdir, ldir):
            if os.path.isdir(d):
                shutil.rmtree(d)
        if loops_ok:
            os.makedirs(fdir)
            for f in os.listdir(ex):
                if any(re.fullmatch(re.escape(f"{a}_loop-{lp}_f") + r"\d\d\.png", f) for lp in loops_ok):
                    shutil.copyfile(os.path.join(ex, f), os.path.join(fdir, f))
        if layers_ok:
            os.makedirs(ldir)
            for ly in layers_ok:
                shutil.copyfile(os.path.join(ex, f"{a}_layer-{ly}.png"), os.path.join(ldir, f"{a}_layer-{ly}.png"))
        held = notes + write_device(a)
        lines.append(f"| {a} | imported | {'<br>'.join(held) or '-'} |")
        print(f"{a}: imported; {len(held)} item(s) held back")
    for f in ("README.txt", "sources.csv", "STATUS.json"):
        p = os.path.join(src, f)
        if os.path.exists(p):
            shutil.copyfile(p, os.path.join(art, f"delivery-{args.round}_{f}"))
    with open(os.path.join(art, f"IMPORT-{args.round}.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"report: art/v2/IMPORT-{args.round}.md")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
