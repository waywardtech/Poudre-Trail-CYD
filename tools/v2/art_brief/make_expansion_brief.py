#!/usr/bin/env python3
"""Build the art brief for the v2 story expansion (briefs 21-64) as a PDF.

  python tools/v2/art_brief/make_expansion_brief.py   -> docs/v2-art-brief-expansion.pdf

Inputs: briefs-expansion.json. Reuses the page styles, the frame and deliverables
pages and the rough-composition drawing from make_art_brief.py, so the two briefs
read as one set. The story behind every painting is docs/v2-story-bible.md.
"""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_art_brief as base   # noqa: E402

OUT_PDF = os.path.join(base.ROOT, "docs", "v2-art-brief-expansion.pdf")
DATE = "December 2026"
VERSION = "1.0"
e = base.e

CHAPTERS = [
    ("Prologue", "Cache la Poudre, 1836–37", "Young Antoine Janis's first season with his father's trapping party: the fall hunt, the cache, the starving winter, the spring hunt and the Green River rendezvous."),
    ("Interlude", "The Claim, 1844–51", "Janis stakes his claim, works at Fort Laramie, marries First Elk Woman and meets Friday at the 1851 treaty council."),
    ("Part One", "Colona, 1858–61", "The town Janis's party founds with their Lakota, Arapaho and Cheyenne families, and the gold-rush wagon trade."),
    ("Side quest", "The gathering at the Council Tree", "A summer gathering of Friday's band and its allies: the camp, a lodge, gathering, a snakebite and recovery, stories, the hunt, races and farewell."),
    ("Part Two", "The Road, 1860–62", "The Pony Express, the telegraph, Mark Twain's coach, young Will Cody, the stage coming to Laporte, and Jack and Virginia Slade."),
    ("Part Three", "High Water, 1863–64", "The year the current game plays: mostly the existing paintings, plus the panic, the closed road and the new post."),
    ("Postlog", "The Door, 1864–today", "Sand Creek's shadow, the rails passing Laporte by, Friday's removal, the 1878 order, Pine Ridge, and the cabin today."),
]

# Existing paintings the expansion reuses, and changes asked of them.
REUSE = [
    ("06 Council Tree", "Part One council and side quest (briefs 36, 39 and 45 show the same tree: keep it consistent)."),
    ("02 Laporte, 03 Janis", "Brief 35 (the store in 1859) is the same room five years younger; brief 50 is the same place two years earlier."),
    ("08 Virginia Dale, 09 Virginia", "Brief 51 is the station being built in 1862; 09 Virginia is reused in Part Two (1862), not 1864."),
    ("02–19", "Part Three reuses the existing set as it is."),
    ("20 Trail map", "New request: deliver the roads, the bridge and the words 'Overland Road' as a separate optional layer, roads-1862, so the game can hide them for the Prologue (1836) and the Interlude (1844)."),
    ("11 Mason, 14 map layers", "The story now follows the historical Joseph Mason, a French-Canadian stockman (later the post's sutler), not a cold speculator. If 11 reads as a villain, soften it in the next round."),
]


def page_cover(briefs):
    return f'''
<section class="page cover">
  <p class="eyebrow">Poudre Trail v2 · Art department brief · Expansion</p>
  <h1>The full story, 1836 to today</h1>
  <p class="lede">{len(briefs)} new paintings for the expanded story, and a splash screen with the game's title: Antoine Janis's first trapping season, the founding of Colona, the stage road, the flood, and the end of Laporte.</p>
  <dl class="meta">
    <div><dt>Version</dt><dd>{VERSION} · {DATE}</dd></div>
    <div><dt>Assets</dt><dd>{len(briefs)} paintings, briefs {briefs[0]["num"]}–{briefs[-1]["num"]}, plus one change to the trail map</dd></div>
    <div><dt>Prepared for</dt><dd>[ARTIST NAME]</dd></div>
    <div><dt>From</dt><dd>[YOUR NAME] · [CONTACT]</dd></div>
  </dl>
  <ol class="toc">
    <li><span>1</span>The expansion and its chapters</li>
    <li><span>2</span>Inventory, by chapter</li>
    <li><span>3</span>Existing paintings reused and changed</li>
    <li><span>4</span>The frame and deliverables (unchanged from the first brief)</li>
    <li><span>5</span>Rounds, accuracy and review</li>
    <li><span>6</span>The briefs</li>
  </ol>
</section>'''


def page_overview():
    rows = "".join(f'<tr><td><strong>{e(a)}</strong></td><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in CHAPTERS)
    return f'''
<section class="page">
  <p class="eyebrow">1 · The expansion</p>
  <h2>From a single season to fifty years</h2>
  <div class="cols">
    <div>
      <p>The first brief covered the game as it was: one journey through the Cache la Poudre valley in May and June 1864. The story now runs from 1836, when Antoine Janis came to the river as a boy of twelve with his father's trapping party, to 1878, when the government's order sent his Lakota wife, and with her the whole family, to Pine Ridge.</p>
      <p>The look does not change. Every rule in the first brief still applies: realistic and painterly, natural light, an earthy palette, people as individuals, no lettering, the same frame, safe areas, loops and file layout.</p>
      <p>What is new is the range of time. Each painting must be right for its year: no roads or buildings in 1836, no stage or telegraph before 1860–62, the town growing and then emptying.</p>
    </div>
    <div>
      <h3>History and licence</h3>
      <p>The story bible (<span class="mono">docs/v2-story-bible.md</span>) marks each scene as documented, as a story people told, or as our invention. Paint invented scenes with the same care for period detail as documented ones.</p>
      <h3>Nations and real people</h3>
      <p>Many of these paintings show Arapaho, Lakota and Cheyenne people, their homes and their work. They are reviewed by advisers from those nations before final art (section 5). Real people (Antoine Janis, First Elk Woman, Friday, Jack and Virginia Slade, Samuel Clemens, Will Cody, Elizabeth Stone) are painted from photographs where they exist.</p>
    </div>
  </div>
  <table class="paths"><thead><tr><th>Chapter</th><th>Title</th><th>What happens</th></tr></thead><tbody>{rows}</tbody></table>
</section>'''


def page_inventory(briefs):
    rows = []
    for s in briefs:
        rows.append(f'''<tr>
  <td class="num">{s["num"]}</td>
  <td><strong>{e(s["title"])}</strong><br><span class="kind">{e(s["kind"])}</span></td>
  <td>{e(s["chapter"])}</td>
  <td><span class="mono">{s["num"]}-{e(s["slug"])}</span></td>
  <td class="n">{len(s["loop_ids"]) or "—"}</td>
  <td class="n">{len(s["layers"]) or "—"}</td>
</tr>''')
    return f'''
<section class="page">
  <p class="eyebrow">2 · Inventory</p>
  <h2>{len(briefs)} new paintings, in story order</h2>
  <table class="inv">
    <thead><tr><th>#</th><th>Painting</th><th>Chapter</th><th>File stem</th><th>Loops</th><th>Layers</th></tr></thead>
    <tbody>{"".join(rows)}</tbody>
  </table>
</section>'''


def page_reuse():
    rows = "".join(f'<tr><td><strong>{e(a)}</strong></td><td>{e(b)}</td></tr>' for a, b in REUSE)
    return f'''
<section class="page">
  <p class="eyebrow">3 · Existing paintings</p>
  <h2>Reused, and one change</h2>
  <p class="intro">The first twenty paintings stay in the game. Several new briefs show the same places in other years; keep them consistent so the player recognises them.</p>
  <table class="paths"><thead><tr><th>Painting</th><th>How the expansion uses it</th></tr></thead><tbody>{rows}</tbody></table>
</section>'''


def page_review():
    return '''
<section class="page">
  <p class="eyebrow">5 · Rounds, accuracy and review</p>
  <h2>How the work moves</h2>
  <div class="cols">
    <div>
      <h3>Rounds</h3>
      <ol>
        <li><strong>Splash and Prologue first</strong> (65, then 21–28): they are being built now. Thumbnails, then finals.</li>
        <li><strong>Interlude and Part One</strong> (29–38).</li>
        <li><strong>Side quest</strong> (39–45), after the Arapaho review of roughs.</li>
        <li><strong>Part Two</strong> (46–53).</li>
        <li><strong>Part Three and Postlog</strong> (54–64).</li>
      </ol>
      <p>Same delivery rules as the first brief: one zip per round, the folder tree and names in section 4, sources logged.</p>
      <h3>Every delivery is checked for</h3>
      <ul>
        <li>The right year: nothing built, worn or carried that did not exist yet.</li>
        <li>Base painting complete behind every loop; subject in the focal band; caption area quiet.</li>
        <li>Reads at 320 × 240 on the device.</li>
      </ul>
    </div>
    <div>
      <h3>Who reviews what</h3>
      <ul>
        <li><strong>Northern Arapaho Tribe</strong> (Wind River), Tribal Historic Preservation Office: Friday, his band, the Council Tree, lodges, the gathering, gathering and hunting, stories (21–22 layers, 32, 33, 36, 39–45, 55, 61). [CONTACT TO ARRANGE]</li>
        <li><strong>Oglala Sioux Tribe</strong> (Pine Ridge), Tribal Historic Preservation Office, and the Janis family if possible: First Elk Woman, the Janis family, Fort Laramie, the 1878 order, Pine Ridge (30, 31, 35, 58, 62, 63).</li>
        <li><strong>Cheyenne nations</strong>: Cheyenne people at the council and gathering (32, 36, 39).</li>
        <li><strong>Fort Collins Museum of Discovery</strong> and the Fort Collins History Connection: Colona, Laporte, Camp Collins, the cabin, Auntie Stone, the railroad (33, 35, 50, 53, 57, 60, 62, 64).</li>
        <li><strong>Virginia Dale Community Club</strong>: the station (51).</li>
      </ul>
      <h3>Never shown</h3>
      <ul>
        <li>Violence against people: Sand Creek, the Hungate killings and Julesburg are shown through those who hear of them or from a distance.</li>
        <li>The inside of the Offerings Lodge (Sun Dance) or any ceremony without permission.</li>
        <li>Clichés: war bonnets on everyone, "noble savage" poses, trophy scalps or ears.</li>
      </ul>
    </div>
  </div>
</section>'''


def page_brief(s):
    loops = "".join(f'<li><span class="mono id">{e(i)}</span>{e(t)}</li>' for i, t in zip(s["loop_ids"], s["loops"]))
    layers = ('<h4>Optional layers</h4><ul class="ids">' + "".join(f'<li><span class="mono id">{e(l)}</span></li>' for l in s["layers"]) + '</ul>') if s["layers"] else ""
    care = f'<div class="care"><h4>Care</h4><p>{e(s["care"])}</p></div>' if s.get("care") else ""
    refs = "".join(f"<li>{e(r)}</li>" for r in s["refs"])
    files = "".join(f'<tr><td class="mono">{e(a)}</td><td>{e(b)}</td></tr>' for a, b in base.files_for(s["num"], s["slug"], s["loop_ids"], s["layers"]))
    return f'''
<section class="page brief">
  <header class="bh">
    <p class="eyebrow">{s["num"]} · {e(s["kind"])} · {e(s["chapter"])}</p>
    <h2>{e(s["title"])}</h2>
    <p class="stem">File stem <span class="mono">{s["num"]}-{e(s["slug"])}</span></p>
  </header>
  <div class="bcols">
    <div class="left">
      {base.rough_svg(s)}
      <p class="cap">Rough composition at half master size. Orange: focal subject. Teal dashed: moving element. Grey: mass. Outline: optional layer or note. Dotted line: how high reading text can rise.</p>
    </div>
    <div class="right">
      <h4>In the game</h4><p>{e(s["use"])}</p>
      <h4>Moment and light</h4><p>{e(s["light"])}</p>
      <h4>Composition</h4><p>{e(s["composition"])}</p>
      <h4>What moves</h4><ul class="ids">{loops}</ul>
      {layers}
      <h4>References</h4><ul class="refs">{refs}</ul>
      {care}
    </div>
  </div>
  <table class="files"><thead><tr><th>Deliver</th><th></th></tr></thead><tbody>{files}</tbody></table>
</section>'''


def main():
    briefs = json.load(open(os.path.join(HERE, "briefs-expansion.json"), encoding="utf-8"))
    briefs.sort(key=lambda s: s["num"])
    for s in briefs:   # the shared rough drawing treats brief 20 specially; nothing here is 20
        assert s["num"] != "20"
    css = base.CSS % {"garamond": base.font_url("EBGaramond[wght].ttf"),
                      "garamond_i": base.font_url("EBGaramond-Italic[wght].ttf"),
                      "franklin": base.font_url("LibreFranklin[wght].ttf")}
    frame = base.page_frame().replace("3 · The frame", "4 · The frame (as in the first brief)")
    deliver = base.page_deliverables().replace("4 · Deliverables", "4 · Deliverables (as in the first brief)")
    body = (page_cover(briefs) + page_overview() + page_inventory(briefs) + page_reuse() + frame + deliver +
            page_review() +
            '<section class="page"><p class="eyebrow">6 · The briefs</p><h2>One page per painting</h2>'
            '<p class="intro">Each brief gives the moment, the composition, what moves, the references, the care it needs, and the exact files to deliver. The rough is a guide to where things sit, not a drawing to follow.</p></section>' +
            "".join(page_brief(s) for s in briefs))
    doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Poudre Trail v2 · Art brief · Expansion</title><style>{css}</style></head><body>{body}</body></html>'
    tmp = tempfile.mkdtemp(prefix="artbrief-x-")
    src = os.path.join(tmp, "brief.html")
    open(src, "w", encoding="utf-8").write(doc)
    if os.path.exists(OUT_PDF):
        os.remove(OUT_PDF)
    subprocess.run([base.find_browser(), "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(tmp, 'prof')}",
                    "--allow-file-access-from-files", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={OUT_PDF}", "file:///" + src.replace("\\", "/")], check=True)
    last = -1
    for _ in range(120):            # msedge.exe can return before the file is written
        if os.path.exists(OUT_PDF):
            size = os.path.getsize(OUT_PDF)
            if size > 0 and size == last:
                break
            last = size
        time.sleep(0.5)
    if not os.path.exists(OUT_PDF):
        sys.exit("PDF was not written")
    print("wrote", os.path.relpath(OUT_PDF, base.ROOT), os.path.getsize(OUT_PDF), "bytes; html:", src)


if __name__ == "__main__":
    main()
