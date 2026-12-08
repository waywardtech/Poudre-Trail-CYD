# Poudre Trail

A history game about the Cache la Poudre valley in northern Colorado, from 1836 to today, on a $15 ESP32 "Cheap Yellow Display".

This branch, `v2`, is the second version: six chapters, a museum-crisp interface over full-screen paintings, and quietly animated art. Version 1, a single 1864 journey, is the [v1.0.0 release](#version-1) on `main`.

<table>
  <tr>
    <td><img src="docs/screenshots/v2/title.png" width="320" alt="Title screen: a dawn view of the valley with 'Cache la Poudre' and '1836 to today' along the top and 'Poudre Trail, tap to read' at the bottom"></td>
    <td><img src="docs/screenshots/v2/scene.png" width="320" alt="The Canyon Mouth, September 15, 1836: trappers and a boy around a fire under a cottonwood, with the scene title at the bottom and Supplies and Map at the top"></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/v2/read.png" width="320" alt="Reading screen for 'Sign by the Water': the story text over the darkened painting, with Decide at the bottom right"></td>
    <td><img src="docs/screenshots/v2/choices.png" width="320" alt="Choice screen: 'What do you do?' with three numbered choices"></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/v2/outcome.png" width="320" alt="Outcome screen: Baptiste's reply in italics, then 'Spirits +2', 'A day passes: Meat -1' and 'This will be remembered', with Continue"></td>
    <td><img src="docs/screenshots/v2/household.png" width="320" alt="Household screen: painted meat, powder horn, remedies and plews with their numbers and gauges, then horses, health and spirits, then standing with the Father, the Arapaho and the Ute"></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/v2/scene-layer.png" width="320" alt="Whose Meadow, September 19, 1836: a trapper and the boy setting traps at a beaver pond, with an Arapaho camp of three lodges and horses across the water"></td>
    <td><img src="docs/screenshots/v2/map.png" width="320" alt="Journey map in 1836: the Prologue's stops from Green River to The Cottonwoods marked in red on the hand-drawn map, with no roads, and zoom buttons"></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/v2/travel-note.png" width="320" alt="The Starving Moon at winter camp, with '2 days on the road: Meat -2, Horses -2, Spirits -1' above the title"></td>
    <td><img src="docs/screenshots/v2/ending.png" width="320" alt="The Prologue's ending, The Name of the River, with choices to go on to 1844, play again, or return to the title"></td>
  </tr>
</table>

*Screenshots taken from the board itself over its serial port. Some scenes still show an earlier painting while their new one is being made (see [The art](#the-art)).*

## The game

You live through the valley's history beside the people who made it, without changing what happened. Antoine Janis first sees the Cache la Poudre as a boy on his father's trapping party in 1836, claims land there in 1844, and lives there with his wife, First Elk Woman, and their family until the 1878 order sends them to Pine Ridge. From 1858 the player is an invented freighting household from Missouri that becomes Janis's partner at Colona.

| Chapter | Years | Stops | Scenes | Endings | You are |
|---|---|---|---|---|---|
| Prologue: *Cache la Poudre* | 1836–1837 | 7 | 30 | 4 | Antoine Janis, aged 12, on his father's trapping party |
| Interlude: *The Claim* | 1844–1851 | 7 | 25 | 3 | Janis at 20: the claim, Fort Laramie, First Elk Woman, Horse Creek |
| Part One: *Colona* | 1858–1861 | 7 | 39 | 4 | The household: the new town, the gathering at the Council Tree |
| Part Two: *The Road* | 1861–1862 | 5 | 23 | 4 | The household on the stage road: the express, the wire, the Slades |
| Part Three: *High Water* | 1863–1864 | 7 | 32 | 5 | The household at Laporte: the soldiers, the flood of June 1864 |
| Postlog: *The Door* | 1864 to today | 6 | 15 | 1 | Short scenes from Sand Creek to the Janis cabin today |

Each chapter can be begun from the title, or reached by finishing the one before. What you did carries forward: an outcome marked **This will be remembered** sets something a later scene, chapter, ending or closing note reads, so a Prologue choice can matter in the Postlog. The rule of the game is that the player may stand beside history but may not rewrite it; choices change the household's supplies, standing and story, never what happened at Sand Creek, the flood or the removals. The full story, sources and the care taken with it are in [docs/v2-story-bible.md](docs/v2-story-bible.md).

The original 1864 journey is still on the card as a seventh entry. The title hides it once Part Three is installed, since Part Three replaces it.

## What's in this build

As of December 6, 2026 (commit `3e2cb2c`):

- **Six chapters**, generated from `tools/chapters/*.py` into `data/ch*/`, each with its own stops, calendar, supply names (meat and plews in 1836, flour and goods in the wagon years), standings and endings.
- **The interface.** The painting runs edge to edge, with text over soft gradient scrims rather than panels; EB Garamond for titles and quotations, Libre Franklin for text and spaced-capital labels. Black and white with hairline rules and numbered choices. Long text pages; choices past three page too.
- **What a choice did.** Each outcome lists the choice's own supply changes, any change in standing (naming a new label: "Friday +5, now Open"), the time it took with the food that time ate ("3 days pass: Food -12"), and "This will be remembered" where it applies. After a journey, the next scene says what the road cost.
- **The Household screen** (Supplies): painted objects for each supply that change with the chapter, exact numbers, gauges against the chapter's starting stock (condition against 100%), a dim outline for an empty stock, and warning colours for low supplies. Standings with the chapter's three people or peoples.
- **The journey map**: the accepted hand-drawn map at three zoom levels, with the chapter's stops and route. Tap a place to travel toward it. The roads, the bridge and "Overland Road" appear from 1862, when the stage road came through.
- **The art view.** Hold a finger on any painting and the text goes, leaving the painting alone. Tap to zoom in (2x, 4x, then back out) around that spot, drag to look around, and hold again to bring the text back. The zoom comes from the full-size painting, so the detail is real.
- **Animated paintings.** Each painting can have up to a few small loops (smoke, water, a horse's tail, a flag) made by the artist as transparent frames; the game plays them behind the text, each at its own speed. Loops that fit stay in memory; larger ones read each next frame from the card as they play. Single-frame loops can sway or flicker.
- **Optional states.** Some paintings change with the story: the Arapaho camp across the pond, a trail of moccasin prints, a grizzly at the carcass, the robbed cache. Each is its own scene on the card, so it costs no memory.
- **Falling snow** for the first snow of 1836, drawn by the game rather than painted.
- **Headroom for faces.** The place, date and buttons sit over the top 45 rows, so paintings keep faces below them; six early portraits are moved down on import to fit.
- **The start-up screen** is the painted splash with its drawn wordmark, built into the firmware so it shows with no card, with its stars and smoke moving. It reports the card's state (checking, ready, missing, files missing, removed) and the game carries on where it was when a removed card is put back.
- **One save slot**, `/saves/slot1.sav`, kept with the chapter and everything the story remembers.

## The art

Paintings are commissioned at 1280 x 960 and imported to the board at 320 x 240 in 16-bit colour. Status:

| Paintings | What | Status |
|---|---|---|
| 01–20 | The first commission: Laporte, the portraits, the flood, the trail map | In the game |
| 21–28 | The Prologue | Finished, with all loops and optional states, in the game |
| 65 | The splash | Finished, built into the firmware |
| 29–38 | The Interlude and Part One | Thumbnails approved; 29, 37 and 38 in production, the rest waiting for cultural review |
| 39–45 | The gathering at the Council Tree | On hold until Arapaho advisers have reviewed the brief |
| 46–64 | Parts Two and Three, the Postlog | To be designed |

Until a painting arrives, its scene shows an existing one in its place (the event's image field names both: `v2:SLUG|FALLBACK`). The briefs are `docs/v2-art-brief.pdf` and `docs/v2-art-brief-expansion.pdf`.

## What you need

- **An ESP32-2432S028R "Cheap Yellow Display"**, the 2.8" 320 x 240 touchscreen, micro-USB with the ILI9341 panel. v2 builds only for this board (`v2-proto`); the USB-C / ST7789 and 3.5" boards are v1 only.
- **A microSD card.** v2 needs one: the paintings, chapters and map live on it (about 17 MB). The setup script's format step wipes the whole card.
- **A USB cable that carries data**, and **a computer with Python 3 and PlatformIO** (`pip install platformio`). On Linux your user needs to be in the `dialout` group.

## Build and flash

```bash
pio run -e v2-proto -t upload     # build v2 and flash it
pio device monitor                # serial log at 115200 baud
```

If the upload hangs at "Connecting...", hold the BOOT button for a couple of seconds and try again. The build uses about 88% of the 1.3 MB app partition (the built-in splash and the Household icons are about 280 KB of it).

On boot the log shows the panel, touch and card (`[TFT] ...`, `[TOUCH] init=ok ...`, `[SD] OK ...`), then `[V2] splash: SD CARD READY` and the title. Each scene logs what it loaded, for example `[V2] 3 loop(s) for 21-p-canyon-fall, 8-bit heap 55020, largest block 42996`.

## The SD card

The card is FAT32. Its v2 files:

```
/data/ch0-prologue/ ... /data/ch5-postlog/   each chapter: chapter.txt, locations.csv, events.csv, trades.csv, events/*.txt
/data/locations.csv, events.csv, ...          the original 1864 journey
/v2/scenes/NN-slug.raw                        each painting, 320 x 240 RGB565 (and NN-slug+ID.raw for an optional state)
/v2/loops/NN-slug.lps                         a painting's animated loops
/v2/map/z2.raw, z4.raw                        the map's 2x and 4x zoom levels (and +roads-1862 versions)
/v2/zoom/z2/, /v2/zoom/z4/                    each scene at 640 x 480 and 1280 x 960, for the art view
/v2/bird.spr                                  the birds over Laporte
/saves/slot1.sav                              the save
```

The game checks for `/v2/scenes/01-cover.raw`, `/v2/scenes/02-laporte.raw` and `/v2/bird.spr` at start-up and says which is missing.

Use the helper script. **Its format options erase the whole card** (it asks you to type `YES` first) and create a 16 GB FAT32 partition labelled `POUDRE` plus an exFAT `STORAGE` partition for the rest. Its copy step copies the v1 files, every `data/ch*/` folder and `data/v2/`.

Windows, from an Administrator PowerShell in the repo root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_and_flash.ps1
```

Linux / macOS: `sudo ./scripts/setup_and_flash.sh` (this one does not copy the v2 files yet; copy them by hand as below).

| Option | Does |
|--------|------|
| 1 | Format the card, copy the game files, build and flash |
| 2 | Format the card only |
| 3 | Copy the game files to an already-formatted `POUDRE` card |
| 4 | Build and flash only |
| 5 | Format and copy, no flashing |

By hand: format the card FAT32, copy each `data/ch*/` folder into `/data/`, `data/v2/` to `/v2/`, and for the original 1864 journey `data/art/` to `/art/` and `data/locations.csv`, `data/events.csv`, `data/trades.csv` and `data/events/` to `/data/`.

## Playing

Everything is touch.

- **A scene** shows its painting and title. Tap it to read.
- **Hold** anywhere on a painting to see it without the text: tap to zoom, drag to pan, hold again to return.
- **Reading**: the text sits over the darkened painting. Tap More for the next page, then Decide.
- **Choices** are numbered. Tap one; the outcome shows the story's answer and what it cost, then Continue.
- **At a stop**: travel on, trade (where there is a post), make camp (rest, or hunt with powder), or save the journey.
- **Supplies** (top right) opens the Household screen; tap anywhere to close it.
- **Map** (top right) opens the journey map: drag to pan, + and – to zoom, tap a place to travel toward it, Close to return.
- **The title** lists the chapters to begin, three to a page, and Load the saved journey.

## Development

Tests run on the host, no hardware needed (Linux or WSL):

```bash
make -C test run                    # 76 engine checks
make -C test prologue && test/test_prologue     # and interlude, colona, road, high_water, postlog:
                                                 # each chapter loads, its calendar and saves work,
                                                 # and hundreds of random playthroughs reach its endings
```

The story is generated, not hand-edited: each chapter is a Python file in `tools/chapters/` (`prologue.py`, `interlude.py`, `colona.py`, `road.py`, `high_water.py`, `postlog.py`) that writes its `data/ch*/` folder through `chapterlib.py`. Run it with `py -3.11 tools/chapters/colona.py` (or `python3`), from that folder. Events carry an optional flag condition (`a&!b&c|d` means a AND NOT b AND (c OR d)), up to three choices with supply, standing, flag and day changes, and an image field.

The art pipeline, all in `tools/v2/`:

| Tool | Does |
|---|---|
| `import_art.py DELIVERY --round rN [--only 21,22]` | Checks an artist's delivery against the brief and imports it: the master to `art/v2/` (kept out of git), and for the card the scene, its loops and its optional states. `--rebuild-device` remakes all of `data/v2/scenes` and `data/v2/loops` from the masters. |
| `make_splash.py` | Builds the painted splash and its loops into `include/v2_splash.h`. |
| `make_map_zoom.py` | Writes the map's zoom levels, with and without the 1862 roads. |
| `make_household_art.py ATLAS HEADER` | Turns the supplies atlas in `assets/` into `include/v2_household_art.h`. |
| `text_fit.py` | Lays out every title, choice and place name in every chapter with the board's own fonts and lists anything the screen would cut. Run it after editing a chapter. |
| `make_review_packets.py` | Writes the packets for the outside reviewers to `docs/review/`. |
| `art_brief/make_expansion_brief.py` | Rebuilds the expansion art brief PDF. |

For testing on the board, the firmware takes commands on its serial port (115200 baud, one per line): `t X Y` taps, `d X0 Y0 X1 Y1` drags, `shot` dumps the screen as RGB565, `state` prints the screen and its touch targets, `splash N` shows a start-up state, `snow on|off|auto` forces the snow, and `put PATH SIZE`, `rm PATH` and `mv FROM TO` manage files on the card without taking it out. [docs/v2-board-checks.md](docs/v2-board-checks.md) lists the checks that need a person at the board and the memory the art can use.

More: [docs/v2-design.md](docs/v2-design.md) (the design and every system above, with measurements), [docs/v2-story-bible.md](docs/v2-story-bible.md) (the history), and `docs/review/` (packets for the Arapaho, Oglala Lakota and Cheyenne advisers, the Fort Collins museum and archive, Overland Trail historians and a fur-trade historian).

Hardware layout: LCD on HSPI (SCLK 14, MOSI 13, MISO 12, DC 2, CS 15, backlight 21), touch on its own pins (25, 32, 39, CS 33, through LovyanGFX's XPT2046 driver), microSD on VSPI (18, 19, 23, CS 5). Touch calibration is in `include/cyd_display.h`.

## Status / known issues

- **Verified on a micro-USB ESP32-2432S028R**: the start-up screen in each of its states, the title and chapter list, the Prologue played through to its ending with every painting, loop and optional state, Part Three played through to an ending, the opening of Colona, the map before 1862, and the Household screen. Loop work peaks at about 4.4 ms of the 33 ms frame.
- **Not yet watched on the board**: the Interlude, Colona, Part Two and the Postlog end to end, taking the card out by hand (mid-scene with loops running, and at start-up), and the other checks in [docs/v2-board-checks.md](docs/v2-board-checks.md).
- **Most new paintings are still to come** (see [The art](#the-art)); scenes without theirs show an earlier painting.
- **Memory is tight.** With a painting's loops loaded, about 40 to 75 KB of usable memory is left. Falling snow needs 41 KB, so it cannot run beside large loops; painting 24, which snows, has only a small loop.
- **Flash is 88% full.**
- **The story is awaiting outside review.** Scenes involving the Arapaho, Lakota and Cheyenne, and the historical record, are being sent to the reviewers named in the story bible; the review packets are in `docs/review/`.
- **One save slot.** No sound.
- **v2 is the micro-USB ILI9341 board only**, and there is no v2 release image yet: build it as above.

## Version 1

Version 1 is a single journey down the Cache la Poudre in May 1864, from Laporte to the high ground that will become Fort Collins, with its whole story compiled into the firmware so it plays without a card. Every version stays on the [Releases page](https://github.com/waywardtech/Poudre-Trail-CYD/releases); [v1.0](https://github.com/waywardtech/Poudre-Trail-CYD/releases/tag/v1.0.0) has one image per board, written at address 0:

```bash
pip install esptool
esptool.py --chip esp32 --port COM4 write_flash 0x0 poudre-trail-v1.0.0-esp32-2432S028R.bin
```

To build v1 from source: `pio run -e esp32-2432S028R -t upload` (micro-USB / ILI9341), `-e esp32-2432S028R-st7789` (USB-C / ST7789) or `-e esp32-3248S035R` (3.5"). The two versions share a card: v2 keeps its files in `/v2/` and its chapters in `/data/ch*/`, and v1 reads `/art/` and `/data/`. `tools/deploy_remote.sh user@host` flashes a board plugged into another machine over SSH. v1's screenshots, made with the PC emulator in `tools/emulator`, are in `docs/screenshots/`.
