# Poudre Trail v2: checks on the board

Checks that need a person at the board, and the memory budget the art has to fit.
Flash the `v2-proto` build and copy `data/` to the card first (`scripts/setup_and_flash.ps1`,
step 5, or by hand as in the README). The serial commands are listed at the top of
`src/v2_proto.cpp`; a serial monitor at 115200 shows the `[V2]` log lines quoted below.

## Taking the card out

Each one should end with the game back where it was, and nothing drawn wrongly.

1. **At the start-up screen.** Power on with no card. The painted splash shows, the stars
   and the fire's smoke move, and the panel says "No SD card". Put the card in: within a
   second it says "SD card ready", and the title follows by itself.
2. **Mid-scene, with loops running.** Begin in 1836; at the Canyon Mouth the smoke,
   riffles and horse's tail move. Pull the card. The splash shows "The SD card was
   removed", with its own stars and smoke moving. Put it back: the Canyon Mouth returns
   with all three loops moving again. The log shows `3 loop(s) for 21-p-canyon-fall`
   both times.
3. **On the reading screen.** As 2, but pull the card while the text is up. Afterwards the
   text is back and the loops are still behind it.
4. **On the map.** Open the map, pull the card, put it back: the map returns.
5. **While a layer shows.** When painting 22 arrives: at "Sign by the Water" the trail of
   prints shows on the slide. Pull and replace the card; the prints are still there.

## Memory

The board has two kinds of free memory. Only the 8-bit heap can hold loops, layers and
snow; the rest takes 32-bit words only. The log line `N loop(s) for SLUG, 8-bit heap H,
largest block B` reports it each time a scene with loops opens.

Measured on 2026-12-06 with painting 21:

| | 8-bit heap |
|---|---|
| A chapter open, no loops | about 103 KB |
| 21's three loops (25x37, 63x19, 12x27; 8 frames each) | 69 KB used, 34 KB left |
| Falling snow (painting 24) | needs 41 KB, in 480-byte pieces |

Frames held in memory are stored one allocation each, and snow one lane at a time, so
a heap in pieces still holds them. A loop that can neither be held nor streamed is left
out, logged, and the painting shows still there.

**What the art can use.** A loop costs `w x h x 4` bytes for its box (the painting and
the finished pixels behind it) plus its frames, `w x h x 3` each, where w and h are the
box in device pixels (a quarter of the master's). A scene keeps up to 40 KB of frames in
memory; a loop past that keeps one frame in memory and reads each next one from the card
as it plays, which costs a short card read per step. Optional layers cost nothing: the
import makes each painting-plus-layer its own scene on the card (`SLUG+ID.raw`). So the
limits are the brief's (each loop's movement within 256 x 192 at master size), and a
painting with more than three loops, or loops that all stream, is worth a look on the
board. For 24, which snows, keep the loops small: snow needs 41 KB of its own.

To check snow with loops: open the scene and send `snow on`. The log says `snow on` with
the heap left, or `no memory for snow (n of 80 lanes ...)` if it would not fit.

## Text

`python tools/v2/text_fit.py` lays out every title, choice and place name in every
chapter with the board's own fonts and lists anything the screen would cut short. Run
it after editing a chapter.
