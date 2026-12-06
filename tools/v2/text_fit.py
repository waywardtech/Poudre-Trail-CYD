#!/usr/bin/env python3
"""Check that every chapter's short text fits the v2 screens, using the board's own fonts.

    python tools/v2/text_fit.py

Reads the smooth fonts in include/v2_fonts.h (glyph advances) and lays out text the way
src/v2_proto.cpp does. It reports what the board would cut short:

  scene title     wrapped at 284 px in the title font; a third line is dropped
  read title      one line at 284 px, else ellipsized ("…")
  ending title    one line at 284 px on the ending's choice screen
  choice label    wrapped at 262 px in the body font; a third line is ellipsized
  place name      one line in spaced capitals before Supplies/Map, about 158 px

Widths are the sum of glyph advances, as TFT_eSPI measures them; anything within
3 px of a limit is listed as tight. Exit status 1 if anything is cut.
"""
import csv, glob, os, re, struct, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEXT_W, NUM_W, PLACE_W = 284, 22, 158


def load_fonts():
    src = open(os.path.join(ROOT, "include", "v2_fonts.h"), encoding="utf-8").read()
    fonts = {}
    for m in re.finditer(r"const uint8_t (FONT_\w+)\[\] PROGMEM = \{(.*?)\};", src, re.S):
        data = bytes(int(x) for x in re.findall(r"\d+", m.group(2)))
        n = struct.unpack(">I", data[:4])[0]
        glyphs = {}
        for i in range(n):
            u, h, w, xa, dy, dx, _ = struct.unpack(">7i", data[24 + i * 28: 24 + (i + 1) * 28])
            glyphs[u] = (xa, dx, w)
        fonts[m.group(1)] = glyphs
    return fonts


FONTS = load_fonts()


def width(font, s):
    """TFT_eSPI's textWidth for a smooth font: the advances, except that a negative
    left bearing on the first glyph adds to it and the last glyph counts its ink."""
    g = FONTS[font]
    total = 0
    for i, ch in enumerate(s):
        if ord(ch) not in g:
            total += g.get(32, (5, 0, 0))[0] + 1      # missing glyph: a space and a pixel
            continue
        xa, dx, w = g[ord(ch)]
        if total == 0 and dx < 0:
            total -= dx
        total += xa if i < len(s) - 1 else dx + w
    return total


def wrap(font, text, w):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}" if line else word
        if width(font, trial) <= w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


problems, tight = [], []


def check(where, kind, text, font, w, max_lines):
    text = text.strip()
    if not text:
        return
    lines = wrap(font, text, w)
    widest = max(width(font, l) for l in lines)
    if len(lines) > max_lines:
        problems.append(f"{where}: {kind} needs {len(lines)} lines (max {max_lines}): {text}")
    elif max_lines == 1 and width(font, text) > w:
        problems.append(f"{where}: {kind} is {width(font, text)} px wide (max {w}): {text}")
    elif w - widest <= 3 and len(lines) == max_lines:
        tight.append(f"{where}: {kind} fits with {w - widest} px to spare: {text}")


def chapters():
    yield "1864", os.path.join(ROOT, "data")
    for d in sorted(glob.glob(os.path.join(ROOT, "data", "ch*"))):
        yield os.path.basename(d), d


def main():
    for name, d in chapters():
        for r in csv.DictReader(open(os.path.join(d, "events.csv"), encoding="utf-8")):
            where = f"{name} {r['id']}"
            check(where, "scene title", r["title"], "FONT_TITLE", TEXT_W, 2)
            check(where, "read title", r["title"], "FONT_TITLE", TEXT_W, 1)
            for k in range(1, 4):
                check(where, f"choice {k}", r.get(f"c{k}_label") or "", "FONT_BODY", TEXT_W - NUM_W, 2)
        for r in csv.DictReader(open(os.path.join(d, "locations.csv"), encoding="utf-8")):
            check(f"{name} {r['id']}", "place name", r["name"].upper(), "FONT_LABEL", PLACE_W, 1)
            check(f"{name} {r['id']}", "travel title", r["name"], "FONT_TITLE", TEXT_W, 2)
        tp = os.path.join(d, "trades.csv")
        if os.path.exists(tp):
            for r in csv.DictReader(open(tp, encoding="utf-8")):
                check(f"{name} trade {r['locationId']}", "trade choice", r["label"], "FONT_BODY", TEXT_W - NUM_W, 2)
        cp = os.path.join(d, "chapter.txt")
        if os.path.exists(cp):
            for line in open(cp, encoding="utf-8"):
                k, _, v = line.partition("=")
                k, v = k.strip(), v.strip()
                if re.fullmatch(r"ending\d+", k) and v.count("|") >= 2:
                    check(f"{name} {k}", "ending title", v.split("|")[1], "FONT_TITLE", TEXT_W, 1)
                elif k in ("lost_title", "trade_title", "title"):
                    check(f"{name} {k}", k.replace("_", " "), v, "FONT_TITLE", TEXT_W, 1)
    for p in problems:
        print("CUT  ", p)
    for t in tight:
        print("TIGHT", t)
    print(f"{len(problems)} cut, {len(tight)} tight")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
