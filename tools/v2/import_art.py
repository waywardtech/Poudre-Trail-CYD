#!/usr/bin/env python3
"""Import an art delivery (docs/v2-art-brief.pdf, pages 6-7) into the repo.

    python tools/v2/import_art.py <unzipped delivery>/poudre-trail-v2-art --round r2

For each of the 20 briefs it checks the delivery against the brief, then:

  art/v2/NN-slug/NN-slug_base.png    the 1280x960 painting (kept in the repo)
  art/v2/NN-slug/NN-slug_thumb.jpg   the artist's thumbnail
  art/v2/NN-slug/NN-slug_loops.csv   the artist's loop table, for reference
  data/v2/scenes/NN-slug.raw         320x240 RGB565 little-endian, row-major (SD: /v2/scenes/)
  data/v2/scenes/NN-slug.png         the same 320x240 image, for checking on a PC
  art/v2/IMPORT-<round>.md           what passed, what was held back and why

Loops and event layers are checked against the brief (4 to 12 full-canvas RGBA frames per
loop) and listed in the report, but not yet converted: the loop converter waits for a
delivery whose frames pass. Layers are held for a visual review. The device files the
artist may include under device/ are never used: this script makes the device files,
so their format always matches the firmware. PSD/ORA masters stay out of the repo
(shared drive). Needs Pillow and numpy.
"""
import argparse, os, re, shutil, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "v2", "art_brief"))
from make_art_brief import ASSETS  # noqa: E402  (brief number -> slug, v1 file, loops, layers)

W, H = 320, 240
MASTER = (1280, 960)


def rgb565_le(img):
    a = np.asarray(img.convert("RGB")).astype(np.uint16)
    v = ((a[..., 0] & 0xF8) << 8) | ((a[..., 1] & 0xFC) << 3) | (a[..., 2] >> 3)
    return v.astype("<u2").tobytes()


def device_image(base):
    return base.convert("RGB").resize((W, H), Image.LANCZOS)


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
    for lp in loops:
        frames = sorted(f for f in files if re.fullmatch(re.escape(f"{a}_loop-{lp}_f") + r"\d\d\.png", f))
        if not frames:
            notes.append(f"loop `{lp}`: not delivered")
            continue
        sizes = {Image.open(os.path.join(ex, f)).size for f in frames}
        if len(frames) < 4 or len(frames) > 12:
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
    ap.add_argument("delivery", help="the unzipped poudre-trail-v2-art folder")
    ap.add_argument("--round", required=True, help="delivery round, e.g. r2 (names the report)")
    ap.add_argument("--only", help="comma-separated brief numbers to import, e.g. 02,20")
    args = ap.parse_args()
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
    for num, (slug, _v1, loops, layers) in sorted(ASSETS.items()):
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
        dev = device_image(Image.open(os.path.join(ex, f"{a}_base.png")))
        with open(os.path.join(scenes, f"{a}.raw"), "wb") as f:
            f.write(rgb565_le(dev))
        dev.save(os.path.join(scenes, f"{a}.png"))
        held = notes + [f"loop `{lp}`: meets the format; needs a device converter (not written yet)" for lp in loops_ok]             + [f"layer `{ly}`: delivered; held for visual review" for ly in layers_ok]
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
