# Poudre Trail v2 design brief

v2 is a reskin. The story, engine and save format stay as they are in v1.0; the look and feel are redesigned around the 2.8" CYD's real capabilities, a contemporary interface, and larger, more realistic, gently animated art. Tracking issue: #5.

## 1. What the hardware can do (measured)

Measured on a 2.8" ESP32-2432S028R (ILI9341, SPI at 27 MHz, no PSRAM) with the v2 branch's `-DCYD_BENCH=1` build:

| Measurement | Result |
|---|---|
| Free heap after boot | 255 KB, largest block 110 KB |
| Redraw the full 320x240 screen | 47 ms, about 21 fps |
| Full-screen 16-bit off-screen buffer (153 KB) | does not fit |
| Half-screen 16-bit buffer (320x120, 77 KB) | fits; pushed in 25 ms |
| Full-screen 8-bit or 4-bit buffer | fits (77 / 38 KB); pushed in 53 ms |
| Small sprite, 48x32 16-bit | 3 KB; pushed in 1 ms |
| SD card read (SPI at 4 MHz) | 412 KB/s |

What follows from this:

- **Never animate the whole screen.** A full redraw is 47 ms, so full-screen animation tops out around 20 fps and stutters. v1's full-screen GIFs work only because they are small and slow.
- **Animate small regions over a still picture.** A 48x32 sprite costs 1 ms, so a dozen small moving things still run at 30+ fps in full colour.
- **Full colour is affordable for stills.** A 320x240 16-bit picture is 150 KB on the card; at 412 KB/s it loads in about 0.4 s. Raising the SD clock (the card was mounted at a conservative 4 MHz; 20 MHz is typical) should cut that to around 0.1 s. To try first.
- **Compose in bands when layering is needed.** A 320x120 16-bit band (77 KB) fits in memory, so the top or bottom half can be composed off-screen without flicker.

## 2. Rendering approach: still scene plus small loops

Each scene is:

1. **A full-screen background** in full 16-bit colour, streamed from the SD card once when the scene opens (raw RGB565 or PNG; whichever decodes faster on the device, to be measured).
2. **A few small animated layers** ("loops"): short sprite-sheet animations drawn over the background at fixed spots, each restoring the background behind it from a saved patch before drawing the next frame. Examples: birds crossing the sky, a camp fire, a bird shifting on a branch, water glinting at the ford, smoke from a chimney, grass moving.
3. **The interface** drawn on top: a title bar and a bottom sheet with text and choices.

Loops follow one rule: **minimal, slow, natural motion.** Each loop is 4 to 12 frames, plays at 6 to 12 fps, and covers a small area (up to about 64x48). The scene should read as a still painting that is quietly alive, never as a cartoon.

If memory or card speed forces it, the fallbacks, in order, are: fewer loop frames; 8-bit palette sprites (256 colours per sprite) for the loops only; then a reduced-colour background with ordered dithering.

## 3. Interface: a contemporary design, after Apple's Human Interface Guidelines

The reference is Apple's [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/) for iOS, adapted to a 2.8" 320x240 resistive screen (about 143 pixels per inch).

**Principles carried over**

- **Content first.** The art fills the screen; interface elements sit over it, not beside it. (v1 shows art in a small box next to the text.)
- **Clear hierarchy.** One title, one block of text, one set of choices per screen. Status details move out of the way until needed.
- **Consistency.** The same components in the same places on every screen: title bar at the top, sheet at the bottom, primary choice in the same spot.
- **Feedback.** Every tap gets a visible pressed state immediately, before the screen changes.

**Adapted specifics**

- **Touch targets at least 40 px tall.** Apple's 44 pt minimum is about 7 mm; at 143 ppi that is about 40 px. The resistive panel is less precise than a phone's, so this is a floor, not a goal. v1's buttons are 18 to 26 px.
**Approved direction (2026-11-24): cinematic, museum-crisp.** The interface should feel like a modern museum or gallery interactive and get out of the way of the paintings. This replaces an earlier iOS-sheet styling.

- **Typography.** Replace the 5x7 bitmap font with smooth anti-aliased `.vlw` fonts (TFT_eSPI smooth fonts). EB Garamond for titles and story text; Libre Franklin in letter-spaced capitals for small labels (place and date, "TAP TO READ", stat names). Both are open licence. Check legibility on the real panel before committing.
- **Layout.** An 8 px spacing grid and 18 px screen margins. Hairline rules (1 px) separate groups; no cards or panels.
- **Text over the painting.** The painting runs edge to edge. Story text and choices sit directly on its lower part, over a gradient that darkens the bottom third (and a lighter one along the top edge for labels). The darkening is applied to pixel rows as the painting streams from SD, so it costs almost nothing. The upper middle of the frame stays clear for the subject and its loops.
- **Buttons and choices.** Square corners (2 px radius at most). The primary action is solid white with black text; secondary actions are a 1 px white outline. Choices are a numbered list (italic 1, 2, 3) separated by hairlines.
- **Status.** A household screen laid out like museum labels: spaced-capital names, large Garamond numbers, reputations in italic. The map is white line-work on black.
- **Colour.** Black and white only, with white at reduced opacity for secondary text. All colour comes from the art.
- **Journey map.** The one screen with its own look: a period government-survey map (hachured Front Range, engraved river, township grid, cartouche, scale of miles) in brown-black ink on buff paper. The base map is an art asset (brief 20, one 320x240 image on SD); the game draws the route, stops and the household's position over it in red, from each stop's `mapX`/`mapY`.
- **Motion in the interface.** Short and functional only: a sheet sliding up (about 150 ms) and pressed states. No decorative transitions that would block input.

**Screens to design:** title, event (art plus sheet with 2 to 3 choices), result ("what changed"), travel menu, camp, trade, map, status sheet, ending.

## 4. Art direction: realistic, grounded in the historical record

Goal: replace v1's stylised art with **more realistic, painterly illustrations** of the Cache la Poudre valley in 1864, researched from period sources so places, buildings, clothing and landscape are plausible.

**Style:** realistic and painterly, in the spirit of 19th-century western landscape painting and illustration (for example the watercolours William Henry Jackson painted from his survey sketches), rather than pixel art. Natural light by time of day: dawn, midday, dusk, night by the fire.

**Production:** each scene is drawn at 320x240 (full screen) with the bottom-sheet area kept visually quiet, plus small sprite sheets for its loops. The look is checked on the real panel, not only on a monitor: the ILI9341's colours and contrast differ from a PC screen.

**Sources to research** (check each item's rights and reuse terms before using it as a direct reference):

| Subject | Sources found so far |
|---|---|
| Antoine Janis, Laporte | Photograph of Janis with Northern Arapaho men, Brady-Handy collection, Library of Congress ([NPS](https://www.nps.gov/people/joseph-antoine-janis.htm)). His log cabin survives in Library Park, Fort Collins ([Wikipedia](https://en.wikipedia.org/wiki/Antoine_Janis)). Laporte history ([losthistory.net](https://losthistory.net/over-land/laporte.html), [FCMoD trail tour](https://fcmod.org/trails/tour2/tour2-laporte.html)). |
| Chief Friday (Warshinun), Arapaho | An 1859-60 photograph of four Arapaho chiefs (identification uncertain) and an 1880 engraving ([Fort Collins History Connection](https://history.fcgov.com/explore/friday), [People of the Poudre, Burris](https://www.fcgov.com/historicpreservation/pdf/poudre.pdf)), a c.1880 studio portrait possibly of Friday ([Carlisle Indian School archive](https://carlisleindian.dickinson.edu/node/25362)), and a Poudre ethnohistory ([Poudre Heritage Alliance](https://poudreheritage.org/wp-content/uploads/poudreethnohistory_full1.pdf)). Portray Arapaho people with care and, ideally, review by Arapaho cultural representatives. |
| Virginia Dale stage station | William Henry Jackson's 1867 painting and 1870 photograph, History Colorado ([History Colorado](https://historycolorado.org/node/3273), [NRHP nomination](https://npgallery.nps.gov/AssetDetail/NRIS/85002562)). The station building still stands. |
| Camp Collins and the 1864 flood | An 1864 map of Camp Collins at CSU Special Collections ([PEHC](https://pehc.colostate.edu/?p=1523)), a Van Lennep sketch of the camp ([Fort Collins History Connection](https://history.fcgov.com/galleries/camp-collins)), and accounts of the June 1864 flood ([PEHC](https://pehc.colostate.edu/?p=1442), [city history](https://history.fcgov.com/explore/city-history)). No photographs of the 1864 flood are known; Denver Public Library flood photos are from 1904. |
| Landscape, buildings, daily life | The Fort Collins Museum of Discovery archive: over 200,000 local photographs and about 1,500 maps; digital scans can be ordered ([collection](https://history.fcgov.com/collections/historic-photographs)). |

**Still to research:** 1860s Overland Trail wagons and harness, settler and army clothing of 1864, Arapaho dress and lodges of the period, the valley's plants and animals (plains cottonwood, willow, magpies, red-tailed hawks, pronghorn, elk) for the loops, and the landforms near each stop.

## 5. Order of work

1. **Prototype one scene end to end** on the device: Laporte, with a full-screen background, two loops (birds, chimney smoke), the new bottom sheet and smooth fonts. Measure load time, frame rate and memory; decide raw RGB565 versus PNG backgrounds and the SD clock.
2. **Build the component set:** title bar, status bar, bottom sheet, buttons with pressed state, result card, paging.
3. **Research and draw the art,** scene by scene, checking each on the panel.
4. **Port every screen** to the new components.
5. **Release v2.0.0:** full tap-through on hardware, then merge `v2` into `main`.

### Status (2026-12-01)

The `v2-proto` build (`src/v2_proto.cpp`) now plays the whole journey in the v2 style: the title, every stop and story with its painting, choices and outcomes, trading, camp, saving and loading (`/saves/slot1.sav`, the same format as v1), the household screen, and the ending.

- **Journey map.** Zooms 1x, 2x and 4x with the + and − buttons. At 2x and 4x, drag to pan. The route, dots, names and the household's pin are redrawn at each zoom, and the names move to avoid each other. Tapping a stop opens a sheet with the distance and days; from the travel screen, "Travel here" goes to the next stop, and "Head this way" goes one stop toward a farther one.
- **SD card.** Copy `data/v2/` to `/v2/`. The 2x and 4x map levels are `data/v2/map/z2.raw` and `z4.raw`, made by `tools/v2/make_map_zoom.py` from the accepted map. Without them the map stays at 1x.
- **Loops.** Only the Laporte painting has loops (birds, smoke, window); they pass behind the text. The other paintings wait on the artist's painted loops.
- **What a choice did (built 2026-12-02).** The outcome screen lists, under the story text: the choice's own supplies ("Food -20, Goods +3"), standing changes with any new label ("Friday +5, now Open"), the time it took and the food that time ate ("3 days pass: Food -12", or "About 6 months pass" at home), and "This will be remembered" when the choice set a flag that a later scene, chapter, ending or coda reads and the event's other choices do not set. The chapter generator writes those flags into each chapter.txt as `remembered`. After a journey, the next screen says what the road cost ("4 days on the road: Food -16, Oxen -8, Spirits -1").
- **The artist's loops (built 2026-12-05).** `tools/v2/import_art.py` turns each delivered loop (4 to 12 full-canvas RGBA frames) into a box at device scale, resized with premultiplied alpha and moved with the painting's headroom shift, and writes them to `data/v2/loops/NN-slug.lps` (SD: `/v2/loops/`; format in the script). When a scene opens, the firmware reads that file into RAM if the card has one, so playing never touches the card. Each loop is a patch like the Laporte birds: renderRows keeps the painting and the finished pixels behind it and draws the current frame into every full render, behind the overlay. Each loop steps at its own fps (modes loop, pingpong, random, and for a single frame code-sway, which rocks it 2 px either way over 3 seconds, and code-flicker, which wavers its strength; code-drift plays still, since the brief gives it no path) and stops above the reading text. A scene holds up to 40 KB of frames in memory, one allocation each; a loop past that keeps one frame in memory and reads the next from the card as it steps (added 2026-12-06 for 22, 25 and 28, whose loops come to 76 to 108 KB). On the board with 21: three loops (25x37, 63x19, 12x27, 8 frames each) take 69 KB of the 8-bit heap, leaving 34 KB, and about 1 ms a frame; leaving the scene frees them. A loop that doesn't fit is left out, logged, and the painting shows still there. Budgets and checks: `docs/v2-board-checks.md`.
- **Optional layers (built 2026-12-06).** A painting's optional states (the camp across the pond in 22, the grizzly in 23) are made scenes of their own at import: `data/v2/scenes/NN-slug+ID.raw`, the painting with the layer over it, so a layer costs no memory. An event asks for one in its image field, `v2:SLUG+ID|FALLBACK`; the firmware opens `SLUG+ID.raw`, keeps the painting's loops running, and if that file is missing blends a layer file in as the painting is read (kept for combinations). The fallback painting shows plain. The Prologue asks for the moccasin prints, the Arapaho camp, the grizzly and the robbed cache.
- **The map by year (built 2026-12-06).** The accepted map has no roads; the roads, the bridge and "Overland Road" are the layer roads-1862. `make_map_zoom.py` writes every level twice (`z2.raw`, `z2+roads-1862.raw`, ...), and the firmware shows the roads when the game's date is 1862 or later. The with-roads files are byte for byte the map the game showed before.
- **The art view (built 2026-12-07).** Holding a finger still on the painting for 0.6 s (on the scene, reading, choice and outcome screens) hides the text, the bars and the scrims. A tap zooms one step around the tapped point, which moves to the centre: 1x, 2x, 4x, then back to 1x. A drag pans, following the finger. Holding again brings the screen back as it was. At 1x the loops and snow keep playing; zoomed, the painting is still. The zoom levels are `/v2/zoom/z2/` (640x480) and `/v2/zoom/z4/` (1280x960), one per scene file and layer state, made by `import_art.py` from the framed masters (headroom included). Each is stored in vertical stripes 160 px wide, top to bottom, so the rows of a 24-row strip under one stripe are one read from the card: reading row by row took 950 ms a frame at 4x, and stripes take 240 to 360 ms, so the pan follows the finger at 3 to 4 frames a second. They come to about 106 MB, so they stay out of git like the masters. Without them the firmware enlarges the 1x painting. The first time after power-on, a line at the bottom says "Tap to zoom" and "Hold to return"; the scene screen says "Hold to view" next to "Tap to read".
- **The painted splash (built 2026-12-06).** Brief 65 is built into the firmware by `tools/v2/make_splash.py` (`include/v2_splash.h`: the 320x240 painting with the drawn wordmark, and its stars and smoke loops, about 214 KB of flash; the build is at 83%). It shows at power-on and whenever the card is out, with the loops playing from flash and the card status below. Until the artist redraws the subtitle with the new dates, the firmware sets "The Cache la Poudre, 1836 to today" under the wordmark.
- **The Household screen (built 2026-12-06).** The household's supplies are painted objects over the current scene, each with its exact number and a five-segment gauge: stock against the chapter's starting allotment (a mark shows stock above it), condition against 100%. The objects change with the chapter (meat, a powder horn and plews in the Prologue; saddlebags and robes in the Interlude; flour, medicine chests, crates and oxen in the wagon chapters). An empty stock leaves a dim outline, and low supplies keep the warning colour. The 16 icons are 38x36 RGB565 plus alpha in flash (`include/v2_household_art.h`, about 67 KB, made by `tools/v2/make_household_art.py` from `assets/household-supplies-atlas.png`).
- **Going on to the next chapter (fixed 2026-12-06).** Choosing "Go on to 1844" at the Prologue's ending rebooted the board: parsing the next chapter's files ran out of memory while the last painting's loops were still held (painting 27's come to about 47 KB). Loading a chapter now first lets go of the scene's loops, layers, snow and open file; the next scene opens its own. Checked on the board: the Prologue played through and on into the Interlude, with 164 KB free after loading.
- **Text that fits (built 2026-12-06).** `tools/v2/text_fit.py` lays out every title, choice and place name in every chapter with the board's own fonts and TFT_eSPI's width rule, and lists anything that would be cut. It found four Prologue place names too long for the top bar, now shortened (Beaver Meadows, The Cottonwoods, The South Bank, Green River).
- **Review packets (2026-12-06).** `tools/v2/make_review_packets.py` writes `docs/review/*.html` and `.pdf`: one packet for each group the story bible's section 8 names, with the questions, the people, the paintings and the full text of the scenes that concern them, taken from the chapter files.
- **Headroom for faces (built 2026-12-05).** The place, date and Supplies/Map labels sit over the top 45 rows of every scene, on a dark band, and six of the first twenty paintings (03, 05, 07, 09, 11, 13) put the heads at rows 12 to 28, under them. The firmware draws scenes 1:1, so the fix is in the device copies: `tools/v2/import_art.py` moves each listed painting down until the head starts at row 42, stretches and blurs the background above the head to fill the gap, and drops the same rows at the bottom, under the title (`HEAD_TOP`; `--rebuild-device` remakes `data/v2/scenes` from the masters, which are unchanged). 21 is listed too (a standing figure at row 38); its loop frames will need the same shift. The art brief now asks for every face below y 200 at master size.
- **Snow (built 2026-12-02).** Falling snow is drawn by code, not a loop: brief 24's storm covers the whole frame, and a loop patch keeps two copies of the painting behind it (about 300 KB for the full screen). Instead 360 flakes fall along 80 fixed, wind-blown lanes, and the renderer keeps only the finished pixels along those lanes plus one bit per pixel for the overlay, about 41 KB, allocated only while it snows. A flake is erased by putting the lane's pixels back; flakes pass behind the text and stop above the reading text. On the board: 3.5 ms a frame (the game holds about 29 fps), 131 KB of heap left in the Prologue while it snows. It falls whenever the scene asks for painting 24 (`24-p-cache`) or 58 (`58-x-laporte-winter`, the Postlog's winter of 1865), even over a fallback. Serial `snow on|off|auto` forces it for testing. The artist delivers 24's base with snow lying but none falling.
- **Testing over serial.** `t X Y` taps, `d X0 Y0 X1 Y1` drags, `state` lists the screen and its touch targets, and `shot` sends the screen as raw RGB565. `put PATH SIZE` followed by the bytes writes a file to the card without taking it out; `splash N` shows a splash state (0 checking, 1 no card, 2 files missing, 3 ready, 4 removed) until tapped.
- **Chapters.** The title offers each chapter on the card: the Prologue (1836, `/data/ch0-prologue/`), the Interlude (1844, `/data/ch1-interlude/`), Part One: Colona (1858, `/data/ch2-colona/`), Part Two: The Road (1861, `/data/ch3-road/`) Part Three: High Water (1863–64, `/data/ch4-high-water/`) and the Postlog: The Door (1864 to today, `/data/ch5-postlog/`). The original 1864 journey (`/data/`, or the built-in story) still gives the title screen its world, and is offered only when Part Three is not on the card. A chapter's ending offers the next one, and the flags the player earned carry into it (and are kept in saves). A chapter's `chapter.txt` sets its calendar, the names of the supplies and standings, its rules (food per day, miles per day, horse wear, hunting, and `home_days`: a choice that long or longer passes at home without eating food) and its endings; without one the engine plays 1864 as before. Saves record their chapter. Images can be `v2:SLUG|FALLBACK`, so a chapter shows its new paintings as they arrive and existing ones until then.
- **SD card splash.** At power-on the game shows a splash painted by code (no card needed) while it checks the card, then goes to the title. If the card is taken out during play the splash comes back ("The SD card was removed") and the game carries on where it was when the card returns. The artist's splash painting and title (brief 65) will replace the coded background.

## 6. Open questions

- Which font family reads best on this panel at 11 to 14 px?
- Raw RGB565 or PNG for backgrounds: card space versus decode time?
- How many loops per scene before frame rate or memory suffers?
- Who draws the art, and under what licence? Decided (2026-12-02): generated art is acceptable for v2. The artist logs every tool and reference in `sources.csv`.
