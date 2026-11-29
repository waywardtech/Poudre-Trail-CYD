#!/usr/bin/env python3
"""Build the v2 art department brief as a PDF.

  python tools/v2/art_brief/make_art_brief.py            -> docs/v2-art-brief.pdf

Inputs: briefs.json (the 20 painting briefs, exported from the v2 design canvas),
data/locations.csv and data/events.csv (where each v1 image is used), data/art/*
(the v1 images, shown as "replaces"). Renders HTML, then prints it to PDF with
headless Microsoft Edge or Chrome. Needs Pillow.
"""
import base64, csv, html, io, json, os, shutil, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONTS = os.path.join(ROOT, "tools", "v2", "fonts")
OUT_PDF = os.path.join(ROOT, "docs", "v2-art-brief.pdf")
DATE = "November 2026"
VERSION = "1.0"

# Brief number -> slug, the v1 image it replaces, moving elements and static layers.
# Loop and layer ids become file names, so they are short, lowercase and hyphenated.
ASSETS = {
    "01": ("cover",         "title.gif",        ["mist", "hawk", "glint"], []),
    "02": ("laporte",       "laporte.gif",      ["smoke", "birds", "glint"], []),
    "03": ("janis",         "janis.png",        ["dust", "lamp"], []),
    "04": ("canyon",        "canyon_mouth.gif", ["riffles", "swallows"], []),
    "05": ("willow",        "willow.png",       ["water", "reeds"], []),
    "06": ("council-tree",  "council_tree.gif", ["leaves", "magpie", "glint"], []),
    "07": ("friday",        "friday.png",       ["dapple", "leaves"], []),
    "08": ("virginia-dale", "virginia_dale.gif",["horse-tail", "dust", "washing"], []),
    "09": ("virginia",      "virginia.png",     ["lamp", "horse"], []),
    "10": ("mason-claim",   "mason_claim.gif",  ["flags", "grass"], []),
    "11": ("mason",         "mason.png",        ["papers", "flag"], []),
    "12": ("fort-collins",  "fort_collins.gif", ["flag", "smoke", "birds"], []),
    "13": ("ames",          "ames.png",         ["map-corner", "tents"], []),
    "14": ("map",           "map_table.png",    ["corner", "cloud-shadow"], ["masons-line", "names", "witness"]),
    "15": ("stone-point",   "old_point.png",    ["trickle", "drop"], []),
    "16": ("trail",         "trail_road.gif",   ["grass", "cloud-shadows", "dust"], ["stage", "pronghorn", "arapaho-family", "patrol"]),
    "17": ("ford",          "river_ford.gif",   ["water", "canvas", "arm"], []),
    "18": ("high-water",    "high_water.gif",   ["flood", "rain", "lightning"], []),
    "19": ("night-camp",    "night_camp.gif",   ["fire", "stars", "lantern"], []),
    "20": ("trail-map",     None,               [], []),
}

# Uses the engine hard-codes (src/poudre_trail_engine.cpp), on top of the CSVs.
ENGINE_USES = {
    "title.gif": ["Title screen"],
    "night_camp.gif": ["Camp screen", "Rest and hunt results", "Journey lost (game over)"],
    "fort_collins.gif": ["Ending screens"],
}


def uses_by_image():
    uses = {}
    with open(os.path.join(ROOT, "data", "locations.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            uses.setdefault(os.path.basename(r["image"]), []).append(f"Stop: {r['name']}")
    with open(os.path.join(ROOT, "data", "events.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            uses.setdefault(os.path.basename(r["image"]), []).append(f"Event: {r['title']}")
    for k, v in ENGINE_USES.items():
        uses.setdefault(k, []).extend(v)
    return uses


def v1_thumb(name):
    if not name:
        return None
    p = os.path.join(ROOT, "data", "art", name)
    if not os.path.exists(p):
        return None
    im = Image.open(p)
    im.seek(0)
    im = im.convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def e(s):
    return html.escape(str(s), quote=True)


def font_url(name):
    return "file:///" + os.path.join(FONTS, name).replace("\\", "/").replace("[", "%5B").replace("]", "%5D")


# --- Rough composition (same drawing rules as the canvas brief template) -----
ZONE_STYLE = {
    "focal": ('#B8741A', 'rgba(232,163,61,0.25)', 2.2, None, "#6E3F06"),
    "loop":  ('#2E7D86', 'rgba(46,125,134,0.14)', 1.6, "5 3", "#1E5960"),
    "mass":  ('none',    'rgba(30,35,40,0.16)', 0, None, "#1E2328"),
    "note":  ('rgba(30,35,40,0.45)', 'none', 1, None, "#1E2328"),
}


def rough_svg(s):
    hy = round((s.get("horizon") or 0) * 480)
    out = [f'<svg viewBox="0 0 640 480" class="rough" role="img" aria-label="Rough composition for {e(s["title"])}">',
           '<rect width="640" height="480" fill="#EFEBE2"/>']
    if hy > 0:
        out.append(f'<rect width="640" height="{hy}" fill="{e(s.get("sky") or "#DCE3EA")}"/>')
        out.append(f'<line x1="0" x2="640" y1="{hy}" y2="{hy}" stroke="rgba(30,35,40,0.6)" stroke-width="2" stroke-dasharray="8 5"/>')
    for z in s.get("zones", []):
        stroke, fill, sw, dash, lc = ZONE_STYLE.get(z.get("kind"), ZONE_STYLE["note"])
        d = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<rect x="{z["x"]}" y="{z["y"]}" width="{z["w"]}" height="{z["h"]}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        out.append(f'<text x="{z["x"] + 7}" y="{z["y"] + 17}" font-size="14" font-weight="600" fill="{lc}">{e(z["label"])}</text>')
    if s.get("num") == "20":   # the map has no scrims or caption: its own UI is in the zones
        out.append('<rect width="640" height="480" fill="none" stroke="#1E2328" stroke-width="3"/></svg>')
        return "".join(out)
    # interface zones on every frame
    out.append('<defs><linearGradient id="bt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.6"/></linearGradient>'
               '<linearGradient id="tp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.3"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs>')
    out.append('<rect width="640" height="55" fill="url(#tp)"/>')
    out.append('<rect y="320" width="640" height="160" fill="url(#bt)"/>')
    out.append('<line x1="0" x2="640" y1="128" y2="128" stroke="rgba(30,35,40,0.55)" stroke-width="1.5" stroke-dasharray="2 4"/>')
    out.append('<text x="18" y="30" font-size="12" font-weight="600" letter-spacing="2" fill="#fff">PLACE — DATE</text>')
    out.append('<text x="18" y="462" font-size="14" fill="#fff">Caption area, darkened</text>')
    out.append('<rect width="640" height="480" fill="none" stroke="#1E2328" stroke-width="3"/>')
    out.append('</svg>')
    return "".join(out)


def files_for(num, slug, loops, layers):
    base = f"{num}-{slug}"
    rows = [(f"masters/{base}.psd", "Layered master, 1280 × 960"),
            (f"thumbnails/{base}_thumb.jpg", "Thumbnail round only"),
            (f"exports/{base}/{base}_base.png", "Complete painting, nothing moving"),
            (f"exports/{base}/{base}_preview.png", "As first seen: base plus frame 1 of each loop" if loops else "Same as base (nothing moves)")]
    for l in loops:
        rows.append((f"exports/{base}/{base}_loop-{l}_f01.png …", f"Moving element “{l}”, one file per frame"))
    for l in layers:
        rows.append((f"exports/{base}/{base}_layer-{l}.png", f"Optional layer “{l}”"))
    if loops:
        rows.append((f"exports/{base}/{base}_loops.csv", "Frame count and speed of each loop"))
    return rows


# --- Page builders -----------------------------------------------------------
def page_cover(briefs):
    return f'''
<section class="page cover">
  <p class="eyebrow">Poudre Trail v2 · Art department brief</p>
  <h1>Visual asset requirements</h1>
  <p class="lede">Every image in the game, the brief for its v2 replacement, and exactly how to deliver it.</p>
  <dl class="meta">
    <div><dt>Version</dt><dd>{VERSION} · {DATE}</dd></div>
    <div><dt>Assets</dt><dd>{len(briefs)}: 19 paintings and one map</dd></div>
    <div><dt>Prepared for</dt><dd>[ARTIST NAME]</dd></div>
    <div><dt>From</dt><dd>[YOUR NAME] · [CONTACT]</dd></div>
  </dl>
  <ol class="toc">
    <li><span>1</span>The project and the look</li>
    <li><span>2</span>Asset inventory: every image, v1 to v2</li>
    <li><span>3</span>The frame: size, safe areas and what moves</li>
    <li><span>4</span>Deliverables: format, folders and names</li>
    <li><span>5</span>Review, accuracy and sign-off</li>
    <li><span>6</span>The twenty briefs</li>
  </ol>
</section>'''


def page_overview():
    return '''
<section class="page">
  <p class="eyebrow">1 · The project and the look</p>
  <h2>A palm-sized gallery of the Cache la Poudre, 1864</h2>
  <div class="cols">
    <div>
      <p>Poudre Trail is a short travel game set in the Cache la Poudre valley in May and June 1864, played on a 2.8-inch touchscreen (the “CYD” board, 320 × 240 pixels). A household travels six stops from Antoine Janis’s store at Laporte to the higher ground that becomes Fort Collins, and decides how to treat the people it meets.</p>
      <p>Version 1 used small 96 × 72 pixel pictures in a box beside the text. Version 2 makes the art the whole screen: each scene is one painting, edge to edge, like a wall in a modern museum. The interface is kept out of the way: thin white lines, a few spaced capital labels, and story text set directly on the darkened lower part of the painting.</p>
      <p>A few small details in each painting move slowly (smoke, birds, water), so the picture feels quietly alive. On this hardware only small areas can move; the rest of the painting is still.</p>
    </div>
    <div>
      <h3>Style</h3>
      <ul>
        <li>Realistic and painterly, in the spirit of 19th-century survey watercolours and western landscape painting. Not pixel art, not cartoon.</li>
        <li>Natural light that sets the mood: dawn, afternoon, dusk, firelight, storm.</li>
        <li>An earthy palette (cottonwood green, sandstone, river grey, dusk blue) with warm light. The interface is black and white, so all colour comes from you.</li>
        <li>People shown as individuals, with dignity and period accuracy. No “Wild West” clichés.</li>
        <li>No lettering painted into scenes. The game sets all titles and text. Lettering that is part of the world (the map, a sign) is fine.</li>
      </ul>
      <h3>The one exception: the trail map</h3>
      <p>Brief 20 is not a painting but an engraved map in the style of the 1850s–1870s government survey maps: brown-black ink, hachured mountains, buff paper. The game draws the route over it in red.</p>
    </div>
  </div>
</section>'''


def page_inventory(briefs, uses):
    rows = []
    for s in briefs:
        slug, v1, loops, layers = ASSETS[s["num"]]
        th = v1_thumb(v1)
        img = f'<img src="{th}" alt="v1 {e(v1)}" class="v1">' if th else '<span class="none">New in v2<br>(drawn by code in v1)</span>'
        used = uses.get(v1, ["Not used in v1 (file on the card, no event points to it)"]) if v1 else ["Journey map screen (opened from any scene)"]
        rows.append(f'''<tr>
  <td class="num">{s["num"]}</td>
  <td>{img}</td>
  <td><span class="mono">{e(v1) if v1 else "—"}</span></td>
  <td><strong>{e(s["title"])}</strong><br><span class="kind">{e(s["kind"])}</span></td>
  <td><span class="mono">{s["num"]}-{slug}</span></td>
  <td class="uses">{"<br>".join(e(u) for u in used)}</td>
  <td class="n">{len(loops) or "—"}</td>
  <td class="n">{len(layers) or "—"}</td>
</tr>''')
    return f'''
<section class="page">
  <p class="eyebrow">2 · Asset inventory</p>
  <h2>Every image in the game, and what replaces it</h2>
  <p class="intro">Version 1 has nineteen images in <span class="mono">/art/</span> on the SD card, each 96 × 72 pixels (animated GIFs for places, still PNGs for people and objects). Each is replaced by one full-screen v2 painting. The trail map, drawn by code in v1, becomes asset 20. Version 1 keeps its own images, so v1 stays playable from the same card.</p>
  <table class="inv">
    <thead><tr><th>#</th><th>v1 image</th><th>v1 file</th><th>v2 asset</th><th>File stem</th><th>Used by</th><th>Loops</th><th>Layers</th></tr></thead>
    <tbody>{"".join(rows)}</tbody>
  </table>
  <p class="note">Not for the artist (drawn by the game): all text, the darkened scrims, buttons and rules, the map and household icons, the red route and position marker on the trail map, and lightning flashes.</p>
</section>'''


def page_frame():
    return '''
<section class="page">
  <p class="eyebrow">3 · The frame</p>
  <h2>Size, safe areas and what moves</h2>
  <div class="cols">
    <div>
      <svg viewBox="0 0 640 480" class="frame" role="img" aria-label="Safe areas at master size 1280 by 960">
        <rect width="640" height="480" fill="#E9E4D8"/>
        <rect y="72" width="640" height="192" fill="rgba(232,163,61,0.28)" stroke="#9A5B0E" stroke-width="2" stroke-dasharray="8 5"/>
        <text x="20" y="170" font-size="17" font-weight="600" fill="#6E3F06">Focal band: y 144–528 px</text>
        <defs><linearGradient id="b2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.72"/></linearGradient>
        <linearGradient id="t2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs>
        <rect width="640" height="55" fill="url(#t2)"/>
        <text x="18" y="33" font-size="13" font-weight="600" letter-spacing="2" fill="#fff">LABEL BAND: y 0–110</text>
        <rect y="320" width="640" height="160" fill="url(#b2)"/>
        <text x="18" y="455" font-size="15" fill="#fff">Caption area: y 640–960, always darkened</text>
        <line x1="0" x2="640" y1="128" y2="128" stroke="#1E2328" stroke-width="2" stroke-dasharray="3 5"/>
        <text x="622" y="146" font-size="14" text-anchor="end" fill="#1E2328">While reading, text can rise to y 256</text>
        <rect width="640" height="480" fill="none" stroke="#1E2328" stroke-width="3"/>
      </svg>
      <p class="cap">Master frame, 1280 × 960 (shown at half size). All positions in this brief are master pixels.</p>
    </div>
    <div>
      <h3>Size and colour</h3>
      <ul>
        <li>Master: <strong>1280 × 960 px</strong>, exactly 4:3, sRGB (IEC 61966-2.1) embedded, 8 bits per channel. Larger is welcome if it is an exact multiple (2560 × 1920).</li>
        <li>On the device it is shown at <strong>320 × 240</strong> in 16-bit colour. Keep grain in skies and flat areas; smooth gradients band.</li>
        <li>Check a 320 × 240 reduction as you work: faces, hands and anything the story names must still read.</li>
      </ul>
      <h3>Safe areas</h3>
      <ul>
        <li><strong>Focal band</strong>, y 144–528: faces, hands and the subject.</li>
        <li><strong>Caption area</strong>, y 640–960: always darkened under text. Keep it quiet (ground, water, grass) but finished.</li>
        <li><strong>Label band</strong>, y 0–110: small labels, lightly darkened.</li>
        <li>While the player reads, text and darkening can cover everything below y 256.</li>
      </ul>
      <h3>Moving elements (loops)</h3>
      <ul>
        <li>One to three per painting; each brief names them.</li>
        <li>Each one fits in <strong>256 × 192 px</strong> at master size (64 × 48 on the device) and sits above y 640 where possible.</li>
        <li><strong>4 to 12 frames</strong>, looping without a visible seam, played at 6 to 15 frames per second.</li>
        <li>The base painting must be complete behind every moving element: we restore the background from it every frame.</li>
        <li>For drift, flicker or sway, one frame is enough; we animate it in code. Say so in the loop table.</li>
      </ul>
    </div>
  </div>
</section>'''


def page_deliverables():
    tree = """poudre-trail-v2-art/                       one folder per delivery, zipped
├── README.txt                             round, date, what changed, open questions
├── sources.csv                            every reference you used (see below)
├── thumbnails/                            thumbnail round only
│   └── NN-slug_thumb.jpg                  1280 × 960 JPEG, quality 85
│       NN-slug_thumb-b.jpg                alternatives: -b, -c
├── masters/
│   └── NN-slug.psd                        layered master (structure below)
└── exports/
    └── NN-slug/                           one folder per asset
        ├── NN-slug_base.png               RGB, no alpha, nothing moving
        ├── NN-slug_preview.png            RGB, as first seen
        ├── NN-slug_loop-ID_f01.png        RGBA, full 1280 × 960 canvas,
        │   NN-slug_loop-ID_f02.png …      element in its exact place
        ├── NN-slug_layer-ID.png           RGBA, full canvas (only where listed)
        └── NN-slug_loops.csv              one row per loop"""
    psd = """NN-slug.psd
├── ref           (hidden; ignored)
├── layer-ID      group, one per optional layer
├── loop-ID       group, one per moving element
│   ├── f01
│   ├── f02 …
└── base          the complete painting"""
    csvtxt = """loop,frames,fps,mode,notes
smoke,8,8,loop,
birds,1,0,code-drift,single bird; game moves it
glint,6,10,pingpong,"""
    return f'''
<section class="page">
  <p class="eyebrow">4 · Deliverables</p>
  <h2>Format, folders and names</h2>
  <div class="cols">
    <div>
      <h3>Delivery folder</h3>
      <pre class="tree">{e(tree)}</pre>
      <p class="small">Zip each delivery as <span class="mono">poudre-trail-v2-art_YYYY-MM-DD_ROUND.zip</span>, where ROUND is <span class="mono">thumbs</span>, <span class="mono">r1</span>, <span class="mono">r2</span> … or <span class="mono">final</span>. Send only the assets in that round; unchanged files can be left out.</p>
      <h3>Layered master</h3>
      <pre class="tree">{e(psd)}</pre>
      <p class="small">Photoshop PSD, sRGB, 8-bit. Inside each group, any number of working layers; we read only group names. Krita or Procreate files are fine if exported to PSD with the same group names.</p>
    </div>
    <div>
      <h3>Naming rules</h3>
      <ul>
        <li><span class="mono">NN</span> is the two-digit brief number, <span class="mono">slug</span> the fixed name in the inventory (for example <span class="mono">02-laporte</span>). Never rename them.</li>
        <li><span class="mono">ID</span> is the loop or layer id listed in each brief (for example <span class="mono">smoke</span>, <span class="mono">masons-line</span>).</li>
        <li>Lowercase ASCII letters, digits and hyphens only. Underscore separates the parts; no spaces.</li>
        <li>Frames are numbered from <span class="mono">f01</span>, two digits, no gaps.</li>
        <li>No version numbers in file names. Each round replaces the last; say what changed in README.txt.</li>
      </ul>
      <h3>Export rules</h3>
      <ul>
        <li>All PNGs 1280 × 960, sRGB embedded, 8 bits per channel, not interlaced.</li>
        <li>Loop frames and layers: transparent everywhere except the element; straight (not premultiplied) alpha; soft edges welcome.</li>
        <li><span class="mono">_base</span> must not contain any loop element or optional layer.</li>
      </ul>
      <h3>Loop table (<span class="mono">NN-slug_loops.csv</span>)</h3>
      <pre class="tree">{e(csvtxt)}</pre>
      <p class="small"><span class="mono">mode</span>: <span class="mono">loop</span>, <span class="mono">pingpong</span>, <span class="mono">random</span> (frames in any order, for flicker), or <span class="mono">code-drift</span> / <span class="mono">code-flicker</span> / <span class="mono">code-sway</span> for a single frame we animate.</p>
      <h3>sources.csv</h3>
      <p class="small"><span class="mono">brief,file_or_title,source,url,licence,how_used</span>: one row per reference, so we can check accuracy and reuse terms.</p>
    </div>
  </div>
</section>
<section class="page">
  <p class="eyebrow">4 · Deliverables, continued</p>
  <h2>Where the files go after delivery</h2>
  <p class="intro">For the developer; the artist only needs the delivery folder. Version 1 is unchanged by any of this: its images stay in <span class="mono">/art/</span>, so one SD card runs either version.</p>
  <table class="paths">
    <thead><tr><th>What</th><th>Location</th><th>Format</th></tr></thead>
    <tbody>
      <tr><td>Layered masters</td><td class="mono">Shared drive: Poudre Trail/v2 art/masters/NN-slug.psd</td><td>Kept out of git (size)</td></tr>
      <tr><td>Delivered exports and CSVs</td><td class="mono">repo: art/v2/NN-slug/</td><td>As delivered, committed</td></tr>
      <tr><td>Sources log</td><td class="mono">repo: art/v2/sources.csv</td><td>Merged across deliveries</td></tr>
      <tr><td>Device background</td><td class="mono">repo: data/v2/scenes/NN-slug.raw → SD: /v2/scenes/</td><td>320 × 240 RGB565 little-endian, 153,600 bytes</td></tr>
      <tr><td>Device loop</td><td class="mono">repo: data/v2/loops/NN-slug-ID.spr → SD: /v2/loops/</td><td>SPR1: cropped frames, RGB565 + 8-bit alpha</td></tr>
      <tr><td>Device layer</td><td class="mono">repo: data/v2/layers/NN-slug-ID.spr → SD: /v2/layers/</td><td>SPR1, one frame, cropped</td></tr>
      <tr><td>v1 images (unchanged)</td><td class="mono">repo: data/art/ → SD: /art/</td><td>96 × 72 GIF and PNG</td></tr>
    </tbody>
  </table>
  <p class="small">The converter from <span class="mono">art/v2/</span> to <span class="mono">data/v2/</span> is still to be written. It will reduce each export to 320 × 240 and crop each loop to its bounding box. The working prototype uses an earlier test file, <span class="mono">/v2/laporte.raw</span>, which will move to this layout.</p>
</section>'''


def page_review():
    return '''
<section class="page">
  <p class="eyebrow">5 · Review, accuracy and sign-off</p>
  <h2>How the work moves</h2>
  <div class="cols">
    <div>
      <h3>Rounds</h3>
      <ol>
        <li><strong>Pitch set first:</strong> 01 The valley, 02 Laporte, 03 Janis at the counter, as finals. These go into the prototype shown to the Janis family and funders.</li>
        <li><strong>Thumbnails</strong> for all twenty (<span class="mono">thumbs</span> round), then one review of composition and accuracy.</li>
        <li><strong>Finals in story order</strong> (<span class="mono">r1</span>, <span class="mono">r2</span> …), each with its loops and layers.</li>
        <li><strong>Final</strong> delivery: every asset, complete, with masters and sources.</li>
      </ol>
      <h3>Every delivery is checked for</h3>
      <ul>
        <li>The folder tree, names and sizes in section 4, exactly.</li>
        <li>Base painting complete behind every loop.</li>
        <li>Subject inside the focal band; caption area quiet.</li>
        <li>Reads at 320 × 240 on the device.</li>
      </ul>
    </div>
    <div>
      <h3>Accuracy and care</h3>
      <ul>
        <li>Three people are historical: Antoine Janis, Chief Friday (Warshinun, Arapaho) and Virginia Slade. Each brief lists sources. The Janis family will review Antoine’s likeness.</li>
        <li>Arapaho people, dress, lodges and objects are reviewed by Arapaho cultural representatives before final art. [CONTACT TO ARRANGE]</li>
        <li>Little Willow, Mason and Peter Ames are invented, but their dress, tools and setting should be correct for 1864.</li>
        <li>Use references for accuracy, not as images to copy. Log every one in <span class="mono">sources.csv</span>.</li>
      </ul>
      <h3>Terms</h3>
      <p>Budget: [YOUR BUDGET]<br>Schedule: [YOUR DATES]<br>Licence: [TERMS TO AGREE]<br>Credit: [HOW THE ARTIST IS CREDITED]</p>
    </div>
  </div>
</section>'''


def page_brief(s, uses):
    slug, v1, loops, layers = ASSETS[s["num"]]
    th = v1_thumb(v1)
    used = uses.get(v1, ["not used in v1"]) if v1 else ["Journey map screen"]
    v1html = (f'<figure class="v1fig"><img src="{th}" alt="" class="v1big"><figcaption>Replaces v1 <span class="mono">{e(v1)}</span> (96 × 72)</figcaption></figure>'
              if th else '<figure class="v1fig"><div class="v1none">Drawn by code in v1</div><figcaption>New in v2</figcaption></figure>')
    loop_rows = "".join(f'<li><span class="mono id">{e(i)}</span>{e(t)}</li>' for i, t in zip(loops, s["loops"])) if loops else f'<li>{e(s["loops"][0])}</li>'
    layer_html = ""
    if layers:
        layer_html = ('<h4>Optional layers</h4><ul class="ids">' +
                      "".join(f'<li><span class="mono id">{e(l)}</span></li>' for l in layers) + '</ul>')
    care = f'<div class="care"><h4>Care</h4><p>{e(s["care"])}</p></div>' if s.get("care") else ""
    refs = "".join(f"<li>{e(r)}</li>" for r in s["refs"])
    files = "".join(f'<tr><td class="mono">{e(a)}</td><td>{e(b)}</td></tr>' for a, b in files_for(s["num"], slug, loops, layers))
    return f'''
<section class="page brief">
  <header class="bh">
    <p class="eyebrow">{s["num"]} · {e(s["kind"])}</p>
    <h2>{e(s["title"])}</h2>
    <p class="stem">File stem <span class="mono">{s["num"]}-{slug}</span> · Used by: {e("; ".join(used))}</p>
  </header>
  <div class="bcols">
    <div class="left">
      {rough_svg(s)}
      <p class="cap">Rough composition at half master size. Orange: focal subject. Teal dashed: moving element. Grey: mass. Dotted line: how high reading text can rise.</p>
      {v1html}
    </div>
    <div class="right">
      <h4>In the game</h4><p>{e(s["use"])}</p>
      <h4>Moment and light</h4><p>{e(s["light"])}</p>
      <h4>Composition</h4><p>{e(s["composition"])}</p>
      <h4>What moves</h4><ul class="ids">{loop_rows}</ul>
      {layer_html}
      <h4>References</h4><ul class="refs">{refs}</ul>
      {care}
    </div>
  </div>
  <table class="files"><thead><tr><th>Deliver</th><th></th></tr></thead><tbody>{files}</tbody></table>
</section>'''


CSS = """
@font-face { font-family: 'EB Garamond'; src: url('%(garamond)s'); font-weight: 400 800; font-style: normal; }
@font-face { font-family: 'EB Garamond'; src: url('%(garamond_i)s'); font-weight: 400 800; font-style: italic; }
@font-face { font-family: 'Libre Franklin'; src: url('%(franklin)s'); font-weight: 100 900; }
@page { size: Letter; margin: 0.55in 0.6in 0.6in; @bottom-right { content: counter(page); } }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: 'Libre Franklin', sans-serif; font-size: 9.6pt; line-height: 1.45; color: #1E2328; }
.page { break-after: page; position: relative; }
.page:last-child { break-after: auto; }
.eyebrow { margin: 0 0 4pt; font-size: 7.6pt; font-weight: 600; letter-spacing: 0.2em; text-transform: uppercase; }
h1, h2 { font-family: 'EB Garamond', serif; font-weight: 500; margin: 0; }
h1 { font-size: 40pt; line-height: 1.05; }
h2 { font-size: 22pt; line-height: 1.15; padding-bottom: 8pt; border-bottom: 1.4pt solid #1E2328; margin-bottom: 12pt; }
h3 { font-size: 7.6pt; font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; color: #5A6168; margin: 12pt 0 4pt; }
h4 { font-size: 7.2pt; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: #5A6168; margin: 8pt 0 2pt; }
p { margin: 0 0 6pt; }
ul, ol { margin: 0 0 6pt; padding-left: 13pt; }
li { margin-bottom: 2.5pt; }
.mono { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 0.92em; }
.small, .cap, .note { font-size: 8.2pt; color: #4A5158; }
.intro { font-size: 10pt; max-width: 6.4in; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 22pt; }
.cover { padding-top: 1.6in; }
.cover .lede { font-family: 'EB Garamond', serif; font-style: italic; font-size: 16pt; margin: 12pt 0 28pt; max-width: 5.6in; }
.meta { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10pt 24pt; border-top: 0.8pt solid #1E2328; padding-top: 12pt; margin: 0 0 36pt; }
.meta dt { font-size: 7.4pt; font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; color: #5A6168; }
.meta dd { margin: 0; font-size: 11pt; }
.toc { list-style: none; padding: 0; border-top: 0.8pt solid #1E2328; }
.toc li { display: flex; gap: 14pt; padding: 7pt 0; border-bottom: 0.5pt solid #C9C4B8; font-family: 'EB Garamond', serif; font-size: 13pt; }
.toc span { font-style: italic; width: 14pt; color: #5A6168; }
table { border-collapse: collapse; width: 100%%; }
th { text-align: left; font-size: 6.8pt; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #5A6168; border-bottom: 0.8pt solid #1E2328; padding: 3pt 4pt; }
td { border-bottom: 0.5pt solid #D5D0C4; padding: 3pt 4pt; vertical-align: middle; }
.inv { font-size: 7.6pt; line-height: 1.3; }
.inv td.num { font-family: 'EB Garamond', serif; font-size: 12pt; font-style: italic; }
.inv .v1 { width: 48px; height: 36px; image-rendering: pixelated; display: block; border: 0.5pt solid #999; }
.inv .none { font-size: 6.4pt; color: #5A6168; display: block; width: 48px; }
.inv .kind { color: #5A6168; }
.inv .uses { font-size: 7pt; }
.inv td.n { text-align: center; }
.note { margin-top: 8pt; }
.frame { width: 100%%; display: block; }
pre.tree { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 7.3pt; line-height: 1.38; background: #F4F1EA; border-left: 2pt solid #1E2328; padding: 7pt 9pt; margin: 0 0 6pt; white-space: pre; overflow: hidden; }
.paths { font-size: 8.4pt; margin: 6pt 0 10pt; }
.paths td.mono { font-size: 7.6pt; }
.brief .bh h2 { margin-bottom: 4pt; }
.brief .stem { font-size: 8pt; color: #4A5158; margin-bottom: 8pt; }
.bcols { display: grid; grid-template-columns: 3.3in 1fr; gap: 16pt; }
.rough { width: 100%%; display: block; font-family: 'Libre Franklin', sans-serif; }
.v1fig { margin: 8pt 0 0; display: flex; gap: 10pt; align-items: center; }
.v1big { width: 96px; height: 72px; image-rendering: pixelated; border: 0.5pt solid #999; }
.v1none { width: 96px; height: 72px; border: 0.5pt dashed #999; font-size: 7pt; color: #5A6168; display: flex; align-items: center; justify-content: center; text-align: center; }
.v1fig figcaption { font-size: 8pt; color: #4A5158; }
.right p { font-size: 9pt; }
.ids { list-style: none; padding: 0; }
.ids li { display: flex; gap: 8pt; font-size: 8.8pt; }
.ids .id { flex: 0 0 78pt; font-weight: 600; }
.refs li { font-size: 8.4pt; }
.care { background: #F3E6D2; padding: 5pt 8pt; margin-top: 6pt; }
.care h4 { color: #6E3F06; margin-top: 0; }
.care p { font-size: 8.6pt; margin: 0; }
.files { margin-top: 10pt; font-size: 7.6pt; }
.files td.mono { font-size: 7.4pt; width: 58%%; }
"""


def find_browser():
    for p in [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              shutil.which("google-chrome") or "", shutil.which("chromium") or ""]:
        if p and os.path.exists(p):
            return p
    sys.exit("Need Microsoft Edge or Chrome to print the PDF")


def main():
    briefs = json.load(open(os.path.join(HERE, "briefs.json"), encoding="utf-8"))
    briefs.sort(key=lambda s: s["num"])
    uses = uses_by_image()
    css = CSS % {"garamond": font_url("EBGaramond[wght].ttf"), "garamond_i": font_url("EBGaramond-Italic[wght].ttf"),
                 "franklin": font_url("LibreFranklin[wght].ttf")}
    body = (page_cover(briefs) + page_overview() + page_inventory(briefs, uses) + page_frame() +
            page_deliverables() + page_review() +
            '<section class="page"><p class="eyebrow">6 · The twenty briefs</p><h2>One page per asset</h2>'
            '<p class="intro">Each brief gives the moment, the composition, what moves, the references, and the exact files to deliver. The rough is a guide to where things sit, not a drawing to follow.</p></section>' +
            "".join(page_brief(s, uses) for s in briefs))
    doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Poudre Trail v2 · Art department brief</title><style>{css}</style></head><body>{body}</body></html>'
    tmp = tempfile.mkdtemp(prefix="artbrief-")
    src = os.path.join(tmp, "brief.html")
    open(src, "w", encoding="utf-8").write(doc)
    os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
    if os.path.exists(OUT_PDF):
        os.remove(OUT_PDF)
    subprocess.run([find_browser(), "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(tmp, 'prof')}",
                    "--allow-file-access-from-files", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={OUT_PDF}", "file:///" + src.replace("\\", "/")], check=True)
    # On Windows msedge.exe can hand off to another process and return early: wait for the file.
    import time
    last = -1
    for _ in range(120):
        if os.path.exists(OUT_PDF):
            size = os.path.getsize(OUT_PDF)
            if size > 0 and size == last:
                break
            last = size
        time.sleep(0.5)
    if not os.path.exists(OUT_PDF):
        sys.exit("PDF was not written")
    print("wrote", os.path.relpath(OUT_PDF, ROOT), os.path.getsize(OUT_PDF), "bytes; html:", src)


if __name__ == "__main__":
    main()
