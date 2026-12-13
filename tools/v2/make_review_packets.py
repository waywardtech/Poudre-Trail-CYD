#!/usr/bin/env python3
"""Review packets for the people outside the team who should check the story.

    python tools/v2/make_review_packets.py [--no-pdf]

docs/v2-story-bible.md (section 8) names who should review what. For each of them this
writes docs/review/<id>.html and .pdf: what the game is, what we are asking, the people
and paintings that concern them, and the full text of every scene they should read,
taken from the chapter data as it stands. Run it again after a chapter changes.

The packets leave two things for the sender to fill in, marked [in square brackets]:
who is writing and how to reach them, and what the project can offer in return.
"""
import argparse, csv, glob, html, json, os, re, subprocess, sys, tempfile, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "docs", "review")
E = html.escape

CHAPTER_YEARS = {"ch0-prologue": "1836–1837", "ch1-interlude": "1844–1851", "ch2-colona": "1858–1861",
                 "ch3-road": "1861–1862", "ch4-high-water": "1863–1864", "ch5-postlog": "1864 to today"}

ABOUT = [
    "<em>Poudre Trail</em> is a small history game about the Cache la Poudre valley in northern Colorado, "
    "played on a pocket-sized touch screen. It follows Antoine Janis, who first saw the valley as a boy with "
    "his father's trapping party in 1836, claimed land there in 1844 and lived there with his wife, First Elk "
    "Woman, and their family until the 1878 order sent them to Pine Ridge, and it follows the people around "
    "him. The player is an invented household that arrives with the gold rush of 1858 and lives through what "
    "the valley lived through: the trading years, the stage road, the soldiers, the flood of 1864, and what "
    "came after.",
    "It is told in six chapters: a Prologue (1836–37), an Interlude (1844–51), <em>Colona</em> (1858–61), "
    "<em>The Road</em> (1861–62), <em>High Water</em> (1863–64), and a closing chapter, <em>The Door</em>, "
    "which runs from Sand Creek in 1864 to the present day. Each scene is a short text and a painting, "
    "followed by one to three choices.",
    "One rule shapes it: <strong>the player may stand beside history, but may not rewrite it.</strong> "
    "Choices change the player's household, their standing with the people around them, and their own story. "
    "They never change what happened. Every statement about the past is either documented, told as a story "
    "people told, or marked to us as invention (a composite character, a meeting we cannot document), and "
    "invention must never contradict the record.",
]

CARE = [
    "Sand Creek is never shown or played. It reaches the player as news, and through what follows.",
    "No violence against people is ever the player's choice. There are no bodies or scalps in the paintings, "
    "which show faces, landscapes and what came after.",
    "No sacred ceremony is played. The Offerings Lodge can be mentioned and seen from a distance, as "
    "preparations; its inside is never shown.",
    "Stories and medicine belong to their people. Which stories are told, by whom and in which season, is "
    "a question for the nation concerned, not for us.",
    "The removals of 1869 and 1878 are atrocities of law. They end the story and are told with their full weight.",
]

GROUPS = [
    {
        "id": "northern-arapaho",
        "title": "For the Northern Arapaho Tribe",
        "to": "Northern Arapaho Tribe, Tribal Historic Preservation Office (Wind River)",
        "why": "Much of the game takes place in Arapaho country, among Arapaho people. Friday and his band, "
               "the gathering at the Council Tree, Little Willow and her family, and the band's removal in "
               "1869 are at its heart. We want them told as your people would recognise, or not told at all.",
        "ask": [
            "<strong>Friday.</strong> We show him as the record does: separated from his people as a boy, "
            "schooled in St. Louis by Thomas Fitzpatrick, back with them from 1838; an interpreter at the 1851 "
            "council; a leader who kept his band at peace through 1864, asked for a reservation on the Cache la "
            "Poudre and was refused. Is that fair to him? Our sources give his names as Warshinun and Teenokuhu. "
            "Which name should the game use, and should his Arapaho names appear?",
            "<strong>Little Willow</strong> is invented: a woman of Friday's band who knows the river and has "
            "a family and a life of her own across the years. Is a composite like her acceptable? Is her name "
            "right, and what should change?",
            "<strong>The gathering at the Council Tree</strong> (Part One, the scenes beginning <code>g_</code>). "
            "The household is invited as guests to the band's summer camp. Is it right to show this at all? "
            "If so: the camp circle, a guest in a lodge, the council, women gathering chokecherries and plums, "
            "a snakebite cared for, stories by the fire and the races. What should be changed, left out, or "
            "kept vague? The seven paintings for these scenes will not be started until you have seen this.",
            "<strong>Words and names.</strong> Any Arapaho words, names or place names in these scenes: are "
            "they right, and may we use them?",
            "<strong>1864 and 1869.</strong> The rations at the camp gate, the fear after the Hungate killings, "
            "and Friday's band leaving the valley. Is anything wrong, missing, or told in a way that hurts?",
            "<strong>Credit.</strong> How would you like the Tribe, or the people who advise us, to be named "
            "in the game, if at all?",
        ],
        "people": [
            ("Friday (Warshinun, Teenokuhu)", "Record. Northern Arapaho leader, c. 1822–1881; schooled in St. Louis; "
             "interpreter; held council beneath the great cottonwood at Boxelder Creek; asked for a reservation "
             "on the Cache la Poudre and was refused; forced out of Colorado in 1869; died at Wind River in 1881."),
            ("Little Willow", "Invented: a composite woman of Friday's band."),
            ("The Arapaho family in the Prologue (1836)", "Invented: a family hunting the beaver meadows, who "
             "give the boy leave to trap there, or not."),
        ],
        "paintings": ["22", "32", "33", "36", "39", "40", "41", "42", "43", "44", "45", "55", "61"],
        "match": r"Arapaho|Friday|Willow|Council Tree",
    },
    {
        "id": "oglala-lakota",
        "title": "For the Oglala Sioux Tribe and the Janis family",
        "to": "Oglala Sioux Tribe, Tribal Historic Preservation Office (Pine Ridge), and descendants of "
              "Antoine Janis and First Elk Woman",
        "why": "First Elk Woman and the Janis family are real people with living descendants. The game "
               "shows her marriage to Antoine Janis in 1846, the family's life on the Cache la Poudre, and "
               "the 1878 order that took them to Pine Ridge. We want her to have a will of her own in the "
               "story, not to be a reward for him, and we want the family's descendants to recognise them.",
        "ask": [
            "<strong>First Elk Woman.</strong> What should the game call her? Do you know her Lakota name, her "
            "family, and how she was related to Red Cloud? Is anything we say about her wrong?",
            "<strong>The marriage and the family.</strong> The Interlude shows her brother's terms and her own "
            "questions to Janis. Is that right for an Oglala marriage of 1846? Is anything here not ours to show?",
            "<strong>1878.</strong> The order that sent Native wives to the reservations, the choice Laporte's "
            "men faced, and the family's years at Pine Ridge. Do you know the text of the order, or the one man "
            "who stayed? Where did Antoine Janis die?",
            "<strong>Her likeness.</strong> There is no known picture of her at this age. The paintings of her "
            "(31, 62, 63) will be drawn from the period. Is there anything they must or must not show: dress, "
            "ornament, how she is placed?",
            "<strong>Lakota people elsewhere in the game</strong>: Fort Laramie in the 1840s, the camp at "
            "Colona, the store. Is anything wrong?",
            "<strong>Credit.</strong> How would the family, or the Tribe, like to be named, if at all?",
        ],
        "people": [
            ("First Elk Woman (Mary Janis)", "Record, with her words and feelings invented. Oglala Lakota, c. 1821 "
             "to after 1905; married to Antoine Janis at Fort Laramie in 1846 through her brother Swift Bird; "
             "mother of between 14 and 16 children; went to Pine Ridge with the family in 1878. The last record "
             "we have of her is the 1905 census at Pine Ridge."),
            ("Antoine Janis", "Record. Trapper, trader, interpreter; claimed land on the Cache la Poudre in "
             "1844; interpreter for Red Cloud's delegations in 1872 and 1877; died in 1890."),
            ("Nicholas Janis", "Record. Antoine's brother, scout and interpreter."),
        ],
        "paintings": ["30", "31", "35", "39", "62", "63"],
        "match": r"Lakota|Oglala|First Elk|Sioux|Pine Ridge|Red Cloud",
    },
    {
        "id": "cheyenne",
        "title": "For the Cheyenne and Arapaho Tribes and the Northern Cheyenne Tribe",
        "to": "Cheyenne and Arapaho Tribes (Oklahoma), Northern Cheyenne Tribe (Montana), and the Sand Creek "
              "Massacre National Historic Site",
        "why": "The game's closing chapter opens with Sand Creek, and Part Three with the fear that led to it. "
               "You and the Historic Site are the authorities on how Sand Creek is remembered. We have tried "
               "to tell it only through its news and its consequences, and we need to know if we have it right.",
        "ask": [
            "<strong>Sand Creek</strong> reaches Laporte as news in December 1864. Is the scene accurate? Is "
            "anything said that should not be, or missing that should be?",
            "<strong>The Hungate killings</strong> (June 1864) are shown with the grief and with the use made "
            "of them to stir fear. The game does not say who did it. Is that right?",
            "<strong>Julesburg (1865)</strong>, the Horse Creek council (1851) and the Fort Wise treaty (1861) "
            "appear as news and as councils. Are the causes and the people right?",
            "<strong>The words we use</strong>: the names of people, bands and places. Any we should change?",
            "<strong>Credit.</strong> How would you like to be named, if at all?",
        ],
        "people": [
            ("The people at Sand Creek", "Record. The game names no one it cannot name from the record."),
        ],
        "paintings": ["32", "39", "54", "56", "58", "59"],
        "match": r"Cheyenne|Sand Creek|Julesburg|Hungate|Chivington|Fort Wise|Horse Creek",
    },
    {
        "id": "fort-collins-history",
        "title": "For the Fort Collins Museum of Discovery and the Fort Collins History Connection",
        "to": "Fort Collins Museum of Discovery, and the Fort Collins History Connection (Fort Collins "
              "Public Library)",
        "why": "The game is set in your valley, from Janis's cabin (now in Library Park) to Camp Collins, the "
               "1864 flood and the founding of Fort Collins. We have built it on Watrous, the History "
               "Connection's collections and the published record, and we would value your eye on what we "
               "say is fact.",
        "ask": [
            "<strong>Open questions</strong> we could not settle:"
            "<ul><li>The exact date and members of the Colona town company (1858, 1859 or 1860).</li>"
            "<li>Whether the telegraph ever reached Laporte.</li>"
            "<li>When the stage stopped running through Laporte (1867 or 1868).</li>"
            "<li>The text of the 1878 order, and the one man who stayed.</li>"
            "<li>Where Antoine Janis died (Pine Ridge or White Clay Creek, Nebraska).</li>"
            "<li>The full name and employer of Janis's father in 1836, and whether Antoine was with him "
            "(Abner Loomis's notes; Janis's letter to Ansel Watrous).</li></ul>",
            "<strong>The local record</strong> in the scenes below: Colona and Laporte, Camp Collins and the "
            "flood of June 9, 1864, Joseph Mason and Special Order No. 1, the county seat and the first train. "
            "Is anything wrong?",
            "<strong>The cabin.</strong> The game ends at the Janis cabin today, in the Heritage Courtyard in "
            "Library Park. Is our description right, and is there anything about its move (1938 or 1939, "
            "sources differ) or its care that we should say?",
            "<strong>Pictures.</strong> Are there photographs or drawings in your collections we should look "
            "at for the paintings of Laporte, the store, Camp Collins or Mason Street?",
        ],
        "people": [
            ("Antoine Janis", "Record."),
            ("Joseph Mason", "Record. French-Canadian stockman who proposed the new site beside his own "
             "claim, and the new post's sutler from 1865. The game keeps his eye for advantage, without villainy."),
            ("Peter Ames", "Invented: a composite army mapmaker, tied to Lt. Joseph Hannah's search for a new "
             "site."),
            ("Elizabeth \"Auntie\" Stone", "Record. Came to Camp Collins in 1864 and ran the officers' mess."),
        ],
        "paintings": ["33", "35", "50", "53", "57", "58", "60", "62", "64"],
        "match": r"Camp Collins|cabin|Colona|flood|High Water|Mason|Laporte|county|Special Order|train",
    },
    {
        "id": "overland-trail",
        "title": "For the Virginia Dale Community Club and Overland Trail historians",
        "to": "Virginia Dale Community Club, and historians of the Overland Trail",
        "why": "Part Two follows the stage road from Julesburg to Virginia Dale in 1861 and 1862, with Jack "
               "and Virginia Slade, and Part Three passes the station in 1864. We tell Slade's story as the "
               "record has it and the legends as stories people told, and we want both right.",
        "ask": [
            "<strong>Jack and Virginia Slade.</strong> Is what the game says of them right, and is each legend "
            "told as a legend? What became of Virginia after 1864?",
            "<strong>The station.</strong> Virginia Dale being built in 1862, and Spotswood's station in 1864. "
            "Are the dates and the people right? Are there pictures we should see?",
            "<strong>The road</strong>: the express, the coaches, the wire and the road ranches in the scenes "
            "below. Is anything wrong?",
        ],
        "people": [
            ("Jack Slade", "Record, with legends told as legends. Division superintendent for the stage "
             "companies, 1858–62; founded Virginia Dale station in 1862; hanged by vigilantes in Virginia City, "
             "Montana, on March 10, 1864."),
            ("Virginia Slade", "Record (a single source for her life after 1864)."),
            ("Jules Beni", "Record. The Julesburg stationkeeper Slade removed; killed by Slade's men in late "
             "August 1861 (the place is disputed)."),
        ],
        "paintings": ["46", "47", "48", "49", "50", "51", "52", "56"],
        "match": r"Slade|Virginia Dale|Spotswood|Beni|coach|express|stage",
    },
    {
        "id": "fur-trade",
        "title": "For a historian of the Rocky Mountain fur trade",
        "to": "A historian of the Rocky Mountain fur trade",
        "why": "The Prologue follows a small trapping party up the Cache la Poudre in the autumn of 1836, "
               "through the winter and the cache that named the river, to the rendezvous on the Green River "
               "in 1837. We want the work, the gear and the season right.",
        "ask": [
            "<strong>The work.</strong> Setting traps and castoreum, plews on hoops, making a cache, the "
            "season's calendar. Is anything wrong or out of period?",
            "<strong>The 1837 rendezvous.</strong> We show Alfred Jacob Miller sketching there, with "
            "Fitzpatrick's caravan. Is the scene right?",
            "<strong>The naming of the river.</strong> We tell the cache story as Janis told it, as a story. "
            "Is that the right way to put it?",
            "<strong>The father.</strong> His full name and employer in 1836 are open questions for us.",
        ],
        "people": [
            ("Antoine Janis the elder", "Record, but unnamed in our sources beyond \"Antoine\"."),
            ("Baptiste, the engagé", "Invented: a composite of the French-Canadian and Métis trappers."),
            ("Alfred Jacob Miller", "Record. At the 1837 rendezvous with Fitzpatrick's caravan."),
        ],
        "paintings": ["21", "22", "23", "24", "25", "26", "27", "28"],
        "match": None,                      # every scene in the Prologue
        "chapters": ["ch0-prologue"],
    },
]


def chapter_info(d):
    info = {}
    for line in open(os.path.join(d, "chapter.txt"), encoding="utf-8"):
        k, _, v = line.partition("=")
        info[k.strip()] = v.strip()
    return info


def scenes_for(group):
    out = []
    for d in sorted(glob.glob(os.path.join(ROOT, "data", "ch*"))):
        ch = os.path.basename(d)
        if group.get("chapters") and ch not in group["chapters"]:
            continue
        info = chapter_info(d)
        places = {r["id"]: r["name"] for r in csv.DictReader(open(os.path.join(d, "locations.csv"), encoding="utf-8"))}
        for r in csv.DictReader(open(os.path.join(d, "events.csv"), encoding="utf-8")):
            body = open(os.path.join(d, r["bodyFile"]), encoding="utf-8").read().strip()
            choices = [(r.get(f"c{k}_label", ""), r.get(f"c{k}_result", "")) for k in (1, 2, 3) if r.get(f"c{k}_label")]
            text = " ".join([r["title"], body] + [a + " " + b for a, b in choices])
            if group["match"] and not re.search(group["match"], text):
                continue
            out.append({"chapter": f"{info.get('title', ch)}, {CHAPTER_YEARS.get(ch, '')}", "place": places.get(r["locationId"], ""),
                        "id": r["id"], "title": r["title"], "body": body, "choices": choices})
    return out


def paintings_for(group):
    briefs = {b["num"]: b for b in json.load(open(os.path.join(ROOT, "tools", "v2", "art_brief", "briefs-expansion.json"), encoding="utf-8"))}
    return [briefs[n] for n in group["paintings"] if n in briefs]


CSS = """
@page { size: Letter; margin: 18mm 18mm 20mm; }
:root { --ink: #1d1c1a; --muted: #5f5b55; --rule: #d8d4cc; --paper: #fbfaf7; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink);
  font: 400 15px/1.55 "Libre Franklin", "Helvetica Neue", Arial, sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 40px 16px 64px; }
h1, h2, h3 { font-family: "EB Garamond", Garamond, Georgia, serif; font-weight: 500; margin: 0; }
h1 { font-size: 36px; line-height: 1.1; }
h2 { font-size: 25px; margin-top: 36px; padding-top: 12px; border-top: 2px solid var(--ink); }
h3 { font-size: 19px; }
.eyebrow { font: 600 11px/1.4 "Libre Franklin", Arial, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.lede { font-family: "EB Garamond", Georgia, serif; font-size: 19px; line-height: 1.45; }
p { margin: 10px 0; max-width: 68ch; }
ol, ul { padding-left: 1.2em; } li { margin: 6px 0; }
.fill { background: #fff3c4; padding: 0 3px; }
dl { display: grid; grid-template-columns: max-content 1fr; gap: 6px 16px; }
dt { font-weight: 600; } dd { margin: 0; }
.painting { padding: 8px 0; border-bottom: 1px solid var(--rule); break-inside: avoid; }
.painting b { font-family: "EB Garamond", Georgia, serif; font-size: 17px; font-weight: 500; }
.small { font-size: 13px; color: var(--muted); }
.scene { padding: 14px 0; border-bottom: 1px solid var(--rule); }
.scene h3 { margin-top: 2px; }
.choices { margin: 8px 0 0; padding-left: 1.2em; }
.choices li { margin: 8px 0; }
.choices .res { display: block; color: var(--muted); font-size: 14px; }
code { font: 13px ui-monospace, Consolas, monospace; }
.note { border-left: 3px solid var(--rule); padding-left: 12px; color: var(--muted); }
"""


def packet(group, date):
    scenes, paintings = scenes_for(group), paintings_for(group)
    h = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f'<title>{E(group["title"])}</title>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:wght@400;500&family=Libre+Franklin:wght@400;600&display=swap">'
         f'<style>{CSS}</style></head><body><main>']
    h.append(f'<p class="eyebrow">Poudre Trail · a request for review · {E(date)}</p>')
    h.append(f'<h1>{E(group["title"])}</h1>')
    h.append(f'<p class="small">To: {E(group["to"])}<br>From: <span class="fill">[the sender\'s name, role and how to reach them]</span></p>')
    h.append(f'<p class="lede">{group["why"]}</p>')
    h.append('<h2>What we are asking</h2><ol>' + "".join(f"<li>{q}</li>" for q in group["ask"]) + "</ol>")
    h.append('<p>Notes on any scene are welcome, by its name (for example <code>' + E(scenes[0]["id"] if scenes else "") +
             '</code>), in whatever form suits you. Anything you tell us not to show, we will not show.</p>')
    h.append('<p>What we can offer in return: <span class="fill">[credit, a fee, copies of the game: to be filled in '
             'by the sender]</span>.</p>')
    h.append('<h2>About the game</h2>' + "".join(f"<p>{p}</p>" for p in ABOUT))
    h.append('<h2>How we handle what is painful</h2><ul>' + "".join(f"<li>{c}</li>" for c in CARE) + "</ul>")
    if group["people"]:
        h.append('<h2>The people in these scenes</h2><dl>' +
                 "".join(f"<dt>{E(n)}</dt><dd>{E(d)}</dd>" for n, d in group["people"]) + "</dl>")
    if paintings:
        h.append('<h2>The paintings</h2><p>The paintings are commissioned and in progress. Those below show '
                 'what concerns you; none will be finished before your review. Each is described as briefed to the artist.</p>')
        for b in paintings:
            care = f'<div class="small">{E(b["care"])}</div>' if b.get("care") else ""
            h.append(f'<div class="painting"><b>{E(b["num"])}. {E(b["title"])}</b> <span class="small">({E(b["chapter"])})</span>'
                     f'<div>{E(b["composition"])}</div>{care}</div>')
    h.append(f'<h2>The scenes ({len(scenes)})</h2>')
    h.append('<p class="note">Each scene is shown as the player reads it: the text, then the choices, each followed '
             'by what happens. Some appear only after an earlier choice.</p>')
    for s in scenes:
        ch = "".join(f'<li>{E(a)}<span class="res">{E(b)}</span></li>' for a, b in s["choices"])
        body = "".join(f"<p>{E(p)}</p>" for p in s["body"].split("\n") if p.strip())
        h.append(f'<div class="scene"><div class="eyebrow">{E(s["chapter"])} · {E(s["place"])} · <code>{E(s["id"])}</code></div>'
                 f'<h3>{E(s["title"])}</h3>{body}<ol class="choices">{ch}</ol></div>')
    h.append(f'<p class="small" style="margin-top:32px">Made from the game\'s chapter files on {E(date)} by tools/v2/make_review_packets.py.</p>')
    h.append("</main></body></html>")
    return "".join(h), len(scenes), len(paintings)


def to_pdf(src, pdf):
    sys.path.insert(0, os.path.join(ROOT, "tools", "v2", "art_brief"))
    from make_art_brief import find_browser
    tmp = tempfile.mkdtemp(prefix="review-")
    if os.path.exists(pdf):
        os.remove(pdf)
    subprocess.run([find_browser(), "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(tmp, 'prof')}",
                    "--no-pdf-header-footer", "--virtual-time-budget=8000", f"--print-to-pdf={pdf}",
                    "file:///" + src.replace("\\", "/")], check=True)
    last = -1
    for _ in range(120):               # the browser can return before the file is written
        if os.path.exists(pdf):
            size = os.path.getsize(pdf)
            if size > 0 and size == last:
                return
            last = size
        time.sleep(0.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--date", default=time.strftime("%B %d, %Y").replace(" 0", " "))
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    for g in GROUPS:
        doc, n, p = packet(g, args.date)
        path = os.path.join(OUT, f"{g['id']}.html")
        open(path, "w", encoding="utf-8", newline="\n").write(doc)
        if not args.no_pdf:
            to_pdf(path, path[:-5] + ".pdf")
        print(f"{g['id']}: {n} scenes, {p} paintings")


if __name__ == "__main__":
    main()
