// v2 game: the whole journey in the approved v2 style, driven by the real engine.
// Build: pio run -e v2-proto -t upload. Assets: data/v2/ copied to /v2/ on the SD
// card (scenes, bird sprite, map zoom levels). Design: docs/v2-design.md section 3.
//
// Style: cinematic, museum-crisp. The painting runs edge to edge; text sits on it
// over gradient scrims (no panels). Black and white only, hairline rules, square
// buttons, numbered choices. EB Garamond for titles and quotes, Libre Franklin for
// text and spaced-capital labels.
//
// Rendering: there is no RAM for a full-screen buffer, so the screen is rebuilt in
// 24-row strips. Each strip is read from the scene's .raw file, darkened by the
// scrim for its rows, has the overlay (text, rules, buttons) drawn into it, then is
// pushed. Smooth-font edges blend against the real strip pixels. Small loops (birds,
// smoke, a flickering window on the Laporte painting) keep the background and the
// finished pixels behind them, so they pass behind the text instead of over it.
//
// The journey map reads a 320x240 window out of one of three zoom levels and draws
// the route, stop names and the household's marker at that scale. Tapping a stop
// offers to travel toward it.
//
// The art view: hold a finger on the painting and the text goes, leaving the painting
// alone. Tap to zoom in (1x, 2x, 4x, then back to 1x) around the tapped point, drag to
// pan, and hold again to bring the text back. The zoom levels are 640x480 and
// 1280x960 copies of the scene on the card (/v2/zoom/z2/, /v2/zoom/z4/), in stripes.
//
// Serial commands (115200, one per line) drive the game from a PC for testing:
//   t X Y          tap at X,Y            d X0 Y0 X1 Y1   drag
//   hold X Y       press and hold at X,Y (the art view)
//   shot           dump the screen: "SHOT 153600\n", raw RGB565 big-endian, "\nEND"
//   state          print the mode, screen and touch targets
//   splash N       show the start-up screen in state N (0-4) until tapped
//   snow on|off|auto   force the falling snow
//   put PATH SIZE  write the next SIZE bytes to PATH on the card ("ACK n" after each 4 KB); rm PATH deletes it;
//   mv FROM TO renames it; ls DIR lists a folder; md5 PATH prints a file's MD5 and size
//   baud N         change the serial speed until the next reset (faster card copies)
#ifdef V2_PROTO

#include <Arduino.h>
#include <climits>
#include <set>
#include <MD5Builder.h>
#include <SD.h>
#include <TFT_eSPI.h>
#include <vector>
#include "cyd_display.h"
#include "poudre_trail_engine.hpp"
#include "v2_fonts.h"
#include "v2_household_art.h"
#include "v2_scene.h"
#include "v2_splash.h"

namespace v2proto {

static TFT_eSPI*   T;
static GameEngine* G;

static constexpr int W = 320, H = 240;
static constexpr int M = 18;          // screen margin (36 px on the 2x canvas)
static constexpr int ROW_H = 40;      // touch target height
static constexpr int STRIP = 24;

static constexpr uint16_t C_WHITE = 0xFFFF;
static constexpr uint16_t C_BLACK = 0x0000;
static constexpr uint16_t C_TEXT  = 0xEF5C;   // #EDEAE3 body text
static constexpr uint16_t C_DIM   = 0xB596;   // white at ~70%
static constexpr uint16_t C_WARN  = 0xFCD3;   // low supplies
static constexpr uint8_t  A_RULE  = 89;       // hairline: white at 35%
static constexpr uint8_t  A_PRESS = 46;       // pressed row: white at 18%

// Map colours.
static constexpr uint16_t C_INK   = 0x9000;   // dark red, readable on the buff paper
static constexpr uint16_t C_PAPER = 0xF71A;   // #F0E2D0 halo behind the names
static constexpr uint16_t C_PIN   = 0xC800;   // the household's marker

// Line heights per font, device px.
static constexpr int LH_TITLE = 25, LH_QUOTE = 21, LH_BODY = 17, LH_LABEL = 12;

static const char* SAVE_PATH = "/saves/slot1.sav";

// --- Colour helpers --------------------------------------------------------
static inline uint16_t blend565(uint16_t bg, uint16_t fg, uint8_t a) {
    // Each channel on its own: blending red and blue in one word lets red's
    // low-order bits spill into blue after the shift, which shows as blue noise
    // wherever the scrim darkens the painting.
    const uint32_t ia = 255 - a;
    uint32_t r = ((fg >> 11) * a + (bg >> 11) * ia + 127) / 255;
    uint32_t g = (((fg >> 5) & 0x3F) * a + ((bg >> 5) & 0x3F) * ia + 127) / 255;
    uint32_t b = ((fg & 0x1F) * a + (bg & 0x1F) * ia + 127) / 255;
    return (uint16_t)((r << 11) | (g << 5) | b);
}

// --- Scrim -----------------------------------------------------------------
// A fixed top scrim for the place/date label, plus a bottom scrim whose top moves
// with the text: 0 at `top`, `a1` at `ramp`, `a2` at the bottom edge.
struct Scrim { int top = H, ramp = H; float a1 = 0, a2 = 0; };
static bool viewOn = false;              // the art view: the painting alone, no text
static int vz = 1, vox = 0, voy = 0;     // its zoom (1, 2, 4) and window origin at that level
static Scrim scrim;
static constexpr int TOP_SCRIM_H = 55;
static constexpr float TOP_SCRIM_A = 0.68f;   // the two-line place/date label needs it on bright skies

static uint8_t scrimAlpha(int y) {
    float t = y < TOP_SCRIM_H && !viewOn ? TOP_SCRIM_A * (1.0f - (float)y / TOP_SCRIM_H) : 0.0f;
    float b = 0;
    if (y >= scrim.top) {
        if (y < scrim.ramp) b = scrim.a1 * (y - scrim.top) / (float)max(1, scrim.ramp - scrim.top);
        else b = scrim.a1 + (scrim.a2 - scrim.a1) * (y - scrim.ramp) / (float)max(1, H - scrim.ramp);
    }
    float a = 1.0f - (1.0f - t) * (1.0f - b);
    return (uint8_t)constrain((int)(a * 255.0f + 0.5f), 0, 255);
}

static inline void darkenRow(uint16_t* px, int n, uint8_t a) {
    if (!a) return;
    for (int i = 0; i < n; ++i) px[i] = blend565(px[i], C_BLACK, a);
}

// --- Overlay: what sits on the painting ------------------------------------
enum OpKind : uint8_t { OP_TEXT, OP_FILL, OP_ARROW, OP_ICON };
struct Op {
    OpKind kind;
    const uint8_t* data;   // OP_TEXT font or OP_ICON RGB565 plus alpha
    String text;
    int x, y, w, h;        // OP_FILL rect; OP_TEXT anchor; OP_ARROW start (w = length)
    uint16_t color;
    uint8_t alpha;         // OP_FILL
    uint8_t datum;         // OP_TEXT
    int y0, y1;            // rows touched
};
static std::vector<Op> ops;

static int lineHeight(const uint8_t* f) {
    return f == FONT_TITLE ? LH_TITLE : f == FONT_QUOTE ? LH_QUOTE : f == FONT_BODY ? LH_BODY : LH_LABEL;
}

static void opText(const uint8_t* font, const String& s, int x, int y, uint16_t c, uint8_t datum = TL_DATUM) {
    int lh = lineHeight(font);
    bool mid = datum == ML_DATUM || datum == MC_DATUM || datum == MR_DATUM;
    int y0 = mid ? y - lh / 2 - 3 : y - 3;
    ops.push_back({OP_TEXT, font, s, x, y, 0, 0, c, 255, datum, y0, y0 + lh + 8});
}
static void opFill(int x, int y, int w, int h, uint16_t c, uint8_t a) {
    ops.push_back({OP_FILL, nullptr, "", x, y, w, h, c, a, 0, y, y + h});
}
static void opIcon(int x, int y, const uint8_t* pixels, uint8_t alpha) {
    ops.push_back({OP_ICON, pixels, "", x, y, household_art::W, household_art::H,
                   0, alpha, 0, y, y + household_art::H});
}
static void opArrow(int x, int y, int len, uint16_t c) {
    ops.push_back({OP_ARROW, nullptr, "", x, y, len, 0, c, 255, 0, y - 5, y + 6});
}

// Touch targets.
enum Action {
    A_NONE, A_READ, A_SCENE, A_MORE, A_DECIDE, A_BACK_READ, A_CONTINUE, A_CHOOSE,
    A_MAP, A_HOUSEHOLD, A_CLOSE_HOUSEHOLD,
    M_CLOSE, M_ZOOM_IN, M_ZOOM_OUT, M_STOP, M_TRAVEL, M_CANCEL
};
static const char* actionName(Action a) {
    static const char* n[] = {"none", "read", "scene", "more", "decide", "back-read", "continue", "choose",
                              "map", "household", "close-household",
                              "map-close", "zoom-in", "zoom-out", "stop", "travel", "cancel"};
    return n[a];
}
struct Hit { int x, y, w, h; Action act; int idx; bool pressable; };
static std::vector<Hit> hits;
static int pressedHit = -1;

static TFT_eSprite* strip;
static File bgFile;
static String sceneSlug;
static String sceneBase, scenePath;   // the open painting, and the scene file it reads
static bool loopsOn = false;     // the Laporte painting's birds, smoke and window
static bool shotOn = false;      // "shot": copy each pushed strip to serial
static bool splashOn = false;    // the SD card screen: painted by code, no card needed
static bool cardLost = false;    // a scene read failed: the card was probably pulled
static void splashRow(uint16_t* row, int y);

// A patch keeps the painting behind a loop (px) and what was finally pushed there
// (fin), so a loop frame can put the text back on top of itself.
struct Patch { int x, y, w, h; uint16_t* px; uint16_t* fin; };
static Patch sky   = {V2_SKY_X, V2_SKY_Y, V2_SKY_W, V2_SKY_H, nullptr, nullptr};
static Patch smoke = {V2_SMOKE_X, V2_SMOKE_Y, V2_SMOKE_W, V2_SMOKE_H, nullptr, nullptr};
static Patch win   = {V2_WINDOW_X, V2_WINDOW_Y, V2_WINDOW_W, V2_WINDOW_H, nullptr, nullptr};
static Patch* patches[] = {&sky, &smoke, &win};

// The artist's loops (/v2/loops/SLUG.lps, made by tools/v2/import_art.py): a box at
// device scale and every frame's colour and alpha, held in RAM while the scene is open
// so playing them never touches the card. Each one is a patch, like the code loops.
// mode: 0 loop, 1 pingpong, 2 random; for one frame the game moves itself, 3 sway
// (rocks side to side inside its box, which has SWAY_PAD spare columns each side)
// and 4 flicker (its strength wavers).
struct ArtLoop {
    Patch p;
    uint8_t frames = 0, fps = 8, mode = 0;
    std::vector<const uint8_t*> fr;          // each frame: w * h * 3 bytes, RGB565 lo, hi, alpha
    bool owned = true;                       // frames were malloc'd (the splash's are in flash)
    bool streamed = false;                   // too big to hold: the current frame is read from the card
    uint32_t fileOff = 0;                    // ... starting here in the open .lps file
    uint8_t* buf = nullptr;                  // ... into this
    int cur = 0, dir = 1, dx = 0;            // dx: the sway's offset now
    uint8_t amp = 255;                       // the flicker's strength now
    uint32_t next = 0, tick = 0;
    const uint8_t* frame() const { return streamed ? buf : fr[cur]; }
    // The frame's colour and alpha over pixel (c, r) of the box, after sway and flicker.
    inline bool at(int c, int r, uint16_t& color, uint8_t& a) const {
        int sc = c - dx;
        if (sc < 0 || sc >= p.w) return false;
        const uint8_t* f = frame() + (r * p.w + sc) * 3;
        if (!f[2]) return false;
        color = f[0] | (f[1] << 8);
        a = amp == 255 ? f[2] : (uint8_t)(f[2] * amp / 255);
        return true;
    }
};
static constexpr int SWAY_PAD = 2;           // must match tools/v2/import_art.py
static constexpr size_t RAM_FRAMES = 40 * 1024;   // a scene's loop frames held in memory; the rest stream
static std::vector<ArtLoop*> artLoops;       // the open scene's loops
static std::vector<Patch*> livePatches;      // the patches renderRows keeps up to date
static std::vector<ArtLoop*> splashLoops;    // the painted splash's, from flash
static std::vector<Patch*> splashPatches;
static std::vector<ArtLoop*>& curLoops();
static std::vector<Patch*>& curPatches();

// Static layers (/v2/layers/SLUG_layer-ID.lps): the optional states of a painting,
// such as the camp across the pond in 22. An event asks for them in its image field
// ("v2:SLUG+ID+ID|FALLBACK"); they are blended into the painting as it is read, so
// the loops and the overlay treat them as part of it.
struct Layer { int x, y, w, h; std::vector<uint8_t*> rows; };   // one allocation per row (w * 3 bytes)
static std::vector<Layer> sceneLayers;

// Falling snow (brief 24's storm) is drawn by code: it covers the whole frame, far
// too big for a patch, which keeps two copies of the painting behind it. Instead
// each flake falls along one of SNOW_LANES fixed, wind-blown paths, and renderRows
// keeps only the finished pixels along those paths, plus one bit per pixel saying
// the overlay (text, rules) drew there. A flake is erased by putting those pixels
// back. 80 lanes x 240 rows cost about 40 KB, held only while it snows.
static constexpr int SNOW_LANES = 80;
static constexpr int SNOW_SLOPE_Q8 = -110;   // the wind: -0.43 px across per row down (from the upper right)
static uint16_t** snowFin = nullptr;         // [lane][y], panel byte order; one allocation per lane
static uint8_t* snowText = nullptr;          // [lane * (H / 8) + y / 8], bit y % 8: overlay pixel
static int16_t laneX0[SNOW_LANES];
static uint8_t lanePh[SNOW_LANES];
static const int8_t SNOW_WOB[32] = {0, 0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 0,
                                    0, 0, -1, -1, -1, -2, -2, -2, -2, -2, -2, -2, -1, -1, -1, 0};
static inline int snowX(int lane, int y) {
    return laneX0[lane] + ((y * SNOW_SLOPE_Q8) >> 8) + SNOW_WOB[((y >> 2) + lanePh[lane]) & 31];
}
struct Flake { int16_t y, lastY; uint8_t lane, spd, len, lastLen, alpha; };   // y in 1/16 px
static constexpr int N_FLAKES = 360;
static Flake flakes[N_FLAKES];
static int textTop = H;           // loops and snow stop above the reading text
static bool snowShown = true;     // false on screens that keep the scene behind them still (household)

// The flake's pixel at row y over the lane's finished pixel (panel order in, native
// out), or -1 where it must not be drawn: off screen, under the text, on the overlay.
static int32_t flakePixel(const Flake& f, int y) {
    if (y < 0 || y >= H || y >= textTop) return -1;
    int x = snowX(f.lane, y);
    if (x < 0 || x >= W) return -1;
    if (snowText[f.lane * (H / 8) + y / 8] & (1 << (y & 7))) return -1;
    uint8_t a = (uint8_t)(f.alpha * (255 - scrimAlpha(y)) / 255);
    return blend565(__builtin_bswap16(snowFin[f.lane][y]), 0xF7BE, a);
}

static uint16_t stripColorAt(uint16_t x, uint16_t y) { return strip->readPixel(x, y); }

// Blend a rectangle of the strip (which holds rows sy.. in panel byte order).
static void stripBlend(int x, int y, int w, int h, int sy, int rows, uint16_t color, uint8_t alpha) {
    int y0 = max(y, sy), y1 = min(y + h, sy + rows);
    int x0 = max(x, 0), x1 = min(x + w, W);
    uint16_t* img = (uint16_t*)strip->getPointer();
    for (int yy = y0; yy < y1; ++yy)
        for (int xx = x0; xx < x1; ++xx) {
            uint16_t& p = img[(yy - sy) * W + xx];
            p = __builtin_bswap16(alpha == 255 ? color : blend565(__builtin_bswap16(p), color, alpha));
        }
}

static void drawOpsInto(int sy, int rows) {
    const uint8_t* loaded = nullptr;
    for (const Op& o : ops) {
        if (o.y1 <= sy || o.y0 >= sy + rows) continue;
        switch (o.kind) {
        case OP_FILL:
            stripBlend(o.x, o.y, o.w, o.h, sy, rows, o.color, o.alpha);
            break;
        case OP_ICON: {
            const int first = max(o.y, sy), last = min(o.y + o.h, sy + rows);
            uint16_t* img = (uint16_t*)strip->getPointer();
            for (int yy = first; yy < last; ++yy) {
                const uint8_t* src = o.data + (yy - o.y) * o.w * 3;
                uint16_t* dest = img + (yy - sy) * W + o.x;
                for (int xx = 0; xx < o.w; ++xx, src += 3) {
                    if (!src[2]) continue;
                    const uint16_t fg = src[0] | (src[1] << 8);
                    const uint8_t a = (src[2] * o.alpha + 127) / 255;
                    dest[xx] = __builtin_bswap16(a == 255 ? fg : blend565(__builtin_bswap16(dest[xx]), fg, a));
                }
            }
            break;
        }
        case OP_ARROW: {
            int y = o.y - sy;
            strip->drawFastHLine(o.x, y, o.w, o.color);
            strip->drawFastHLine(o.x, y + 1, o.w - 1, o.color);
            for (int i = 1; i <= 4; ++i) {
                strip->drawPixel(o.x + o.w - 1 - i, y - i, o.color);
                strip->drawPixel(o.x + o.w - 1 - i, y + 1 + i, o.color);
                strip->drawPixel(o.x + o.w - 2 - i, y - i, o.color);
                strip->drawPixel(o.x + o.w - 2 - i, y + 1 + i, o.color);
            }
            break;
        }
        case OP_TEXT:
            if (o.data != loaded) {
                if (loaded) strip->unloadFont();
                strip->loadFont(o.data);
                strip->setCallback(stripColorAt);
                loaded = o.data;
            }
            strip->setTextColor(o.color);
            strip->setTextDatum(o.datum);
            strip->drawString(o.text, o.x, o.y - sy);
            break;
        }
    }
    if (loaded) strip->unloadFont();
}

// Rebuild rows [y0, y1): painting, scrim, overlay. Also refreshes loop patches.
static bool readZoomRows(uint16_t* img, int sy, int rows);

static uint32_t renderRows(int y0, int y1) {
    uint32_t t0 = millis();
    y0 = max(0, y0); y1 = min(H, y1);
    uint16_t* img = (uint16_t*)strip->getPointer();
    const bool zoomed = viewOn && vz > 1;   // loops, layers and snow are drawn at 1x only
    for (int sy = y0; sy < y1; sy += STRIP) {
        int rows = min(STRIP, y1 - sy);
        const int want = rows * W * 2;
        int got = -1;
        if (zoomed) {
            got = readZoomRows(img, sy, rows) ? want : -1;
        } else if (splashOn) {
            for (int r = 0; r < rows; ++r) splashRow(&img[r * W], sy + r);
            got = want;
        } else if (bgFile) {
            got = bgFile.seek((uint32_t)sy * W * 2) ? bgFile.read((uint8_t*)img, want) : -1;
            if (got != want)       // retry once on a short read
                got = bgFile.seek((uint32_t)sy * W * 2) ? bgFile.read((uint8_t*)img, want) : -1;
        }
        if (got != want) { memset(img, 0x10, want); if (bgFile) cardLost = true; }   // missing scene: near black
        if (!splashOn && !zoomed)
            for (const Layer& L : sceneLayers)
                for (int r = 0; r < rows; ++r) {
                    int yy = sy + r;
                    if (yy < L.y || yy >= L.y + L.h) continue;
                    const uint8_t* f = L.rows[yy - L.y];
                    uint16_t* d = &img[r * W + L.x];
                    for (int c = 0; c < L.w; ++c, f += 3)
                        if (f[2]) d[c] = f[2] == 255 ? (uint16_t)(f[0] | (f[1] << 8)) : blend565(d[c], f[0] | (f[1] << 8), f[2]);
                }
        if (!zoomed)
            for (Patch* p : curPatches())
                for (int r = 0; r < rows; ++r) {
                    int yy = sy + r;
                    if (yy < p->y || yy >= p->y + p->h) continue;
                    memcpy(&p->px[(yy - p->y) * p->w], &img[r * W + p->x], p->w * 2);
                }
        for (int r = 0; r < rows; ++r) {
            uint16_t* row = &img[r * W];
            darkenRow(row, W, scrimAlpha(sy + r));
            for (int x = 0; x < W; ++x) row[x] = __builtin_bswap16(row[x]);   // sprite order
        }
        if (snowFin && !zoomed)   // the darkened painting along each snow lane, before the overlay
            for (int r = 0; r < rows; ++r)
                for (int l = 0; l < SNOW_LANES; ++l) {
                    int x = snowX(l, sy + r);
                    if (x >= 0 && x < W) snowFin[l][sy + r] = img[r * W + x];
                }
        drawOpsInto(sy, rows);
        if (snowFin && !zoomed)   // what was finally pushed there, and whether the overlay drew it
            for (int r = 0; r < rows; ++r)
                for (int l = 0; l < SNOW_LANES; ++l) {
                    int yy = sy + r, x = snowX(l, yy);
                    if (x < 0 || x >= W) continue;
                    uint16_t v = img[r * W + x];
                    uint8_t& bits = snowText[l * (H / 8) + yy / 8];
                    if (v != snowFin[l][yy]) bits |= (uint8_t)(1 << (yy & 7));
                    else bits &= (uint8_t)~(1 << (yy & 7));
                    snowFin[l][yy] = v;
                }
        if (!zoomed)
            for (Patch* p : curPatches())   // what was finally pushed behind each loop: painting, scrim, overlay
                for (int r = 0; r < rows; ++r) {
                    int yy = sy + r;
                    if (yy < p->y || yy >= p->y + p->h) continue;
                    for (int c = 0; c < p->w; ++c)
                        p->fin[(yy - p->y) * p->w + c] = __builtin_bswap16(img[r * W + p->x + c]);
                }
        if ((splashOn || snowShown) && !zoomed)   // the artist's loops at their current frame, behind the overlay
            for (const ArtLoop* L : curLoops()) {
                const Patch& p = L->p;
                for (int r = 0; r < rows; ++r) {
                    int yy = sy + r;
                    if (yy < p.y || yy >= p.y + p.h || yy >= textTop) continue;
                    uint8_t a = scrimAlpha(yy);
                    for (int c = 0; c < p.w; ++c) {
                        int pi = (yy - p.y) * p.w + c;
                        uint16_t fc; uint8_t fa;
                        if (!L->at(c, yy - p.y, fc, fa)) continue;
                        uint16_t base = a ? blend565(p.px[pi], C_BLACK, a) : p.px[pi];
                        if (p.fin[pi] != base) continue;          // the overlay drew here
                        uint16_t v = blend565(p.px[pi], fc, fa);
                        img[r * W + p.x + c] = __builtin_bswap16(a ? blend565(v, C_BLACK, a) : v);
                    }
                }
            }
        if (snowFin && snowShown && !splashOn && !zoomed)   // the flakes where they are now, so a re-render or a shot keeps them
            for (const Flake& f : flakes)
                for (int i = 0; i < f.lastLen; ++i) {
                    int y = f.lastY + i;
                    if (y < sy || y >= sy + rows) continue;
                    int32_t c = flakePixel(f, y);
                    if (c >= 0) img[(y - sy) * W + snowX(f.lane, y)] = __builtin_bswap16((uint16_t)c);
                }
        if (shotOn) Serial.write((const uint8_t*)img, rows * W * 2);
        T->setSwapBytes(false);     // strip is already in panel byte order
        T->pushImage(0, sy, W, rows, img);
        T->setSwapBytes(true);
    }
    return millis() - t0;
}

// --- Loops -----------------------------------------------------------------
static uint16_t compose[64 * 64];

struct Sprite { int frames = 0, w = 0, h = 0; std::vector<uint8_t> data; };
static Sprite birdSpr;

static bool loadSprite(const char* path, Sprite& s) {
    File f = SD.open(path);
    if (!f) return false;
    char magic[4]; f.read((uint8_t*)magic, 4);
    if (memcmp(magic, "SPR1", 4) != 0) { f.close(); return false; }
    s.frames = f.read(); s.w = f.read(); s.h = f.read();
    s.data.resize((size_t)s.frames * s.w * s.h * 3);
    f.read(s.data.data(), s.data.size());
    f.close();
    return true;
}

// Push the compose buffer (w x h at screen x,y, inside patch p) with the scrim
// applied. Wherever the last full render drew something over the painting (text,
// rules), that pixel wins, so the loop passes behind the overlay.
static void pushClipped(const Patch& p, int x, int y, int w, int h) {
    int vis = min(h, textTop - y);
    if (vis <= 0) return;
    for (int r = 0; r < vis; ++r) {
        uint8_t a = scrimAlpha(y + r);
        int pr = y - p.y + r;
        for (int c = 0; c < w; ++c) {
            int pi = pr * p.w + (x - p.x + c);
            uint16_t base = a ? blend565(p.px[pi], C_BLACK, a) : p.px[pi];
            uint16_t& v = compose[r * w + c];
            v = p.fin[pi] != base ? p.fin[pi] : (a ? blend565(v, C_BLACK, a) : v);
        }
    }
    T->pushImage(x, y, w, vis, compose);
}

struct Bird { float x, y, vx, phase; int lastX, lastY; };
static Bird birds[3];

static void initBirds() {
    for (int i = 0; i < 3; ++i)
        birds[i] = {-30.0f - i * 22.0f, 8.0f + i * 7.0f + (i == 1 ? 5 : 0), 0.55f + 0.05f * i,
                    (float)i * 1.7f, -999, -999};
}

static void drawBirds(uint32_t frame) {
    const int bw = birdSpr.w, bh = birdSpr.h;
    for (Bird& b : birds) {
        b.x += b.vx;
        if (b.x > W + 10) b.x = -40;
        int nx = (int)b.x, ny = (int)(b.y + 2.0f * sinf(frame * 0.03f + b.phase));
        int x0 = min(nx, b.lastX == -999 ? nx : b.lastX), y0 = min(ny, b.lastY == -999 ? ny : b.lastY);
        int x1 = max(nx, b.lastX == -999 ? nx : b.lastX) + bw, y1 = max(ny, b.lastY == -999 ? ny : b.lastY) + bh;
        x0 = max(x0, 0); x1 = min(x1, sky.w); y0 = max(y0, 0); y1 = min(y1, sky.h);
        b.lastX = nx; b.lastY = ny;
        int cw = x1 - x0, ch = y1 - y0;
        if (cw <= 0 || ch <= 0 || cw * ch > (int)(sizeof(compose) / 2)) continue;
        for (int r = 0; r < ch; ++r)
            memcpy(&compose[r * cw], &sky.px[(y0 + r) * sky.w + x0], cw * 2);
        int f = ((frame / 4) + (int)(b.phase * 3)) % birdSpr.frames;
        const uint8_t* fp = &birdSpr.data[(size_t)f * bw * bh * 3];
        for (Bird& o : birds) {
            int ox = (int)o.x, oy = (o.lastY == -999 ? (int)o.y : o.lastY);
            for (int sy = 0; sy < bh; ++sy) for (int sx = 0; sx < bw; ++sx) {
                int cx = ox + sx - x0, cy = oy + sy - y0;
                if (cx < 0 || cy < 0 || cx >= cw || cy >= ch) continue;
                const uint8_t* p = &fp[(sy * bw + sx) * 3];
                if (p[2]) compose[cy * cw + cx] = blend565(compose[cy * cw + cx], p[0] | (p[1] << 8), p[2]);
            }
        }
        pushClipped(sky, sky.x + x0, sky.y + y0, cw, ch);
    }
}

struct Puff { float x, y, r, life; };
static Puff puffs[7];

static void drawSmoke(uint32_t frame) {
    if (frame % 2) return;
    for (int i = 0; i < 7; ++i) {
        Puff& p = puffs[i];
        if (p.life <= 0 && random(100) < 6)
            p = {(float)(V2_CHIMNEY_X - smoke.x), (float)(V2_CHIMNEY_Y - smoke.y - 2), 2.0f, 1.0f};
        if (p.life > 0) {
            p.y -= 0.45f; p.x += 0.18f + 0.15f * sinf((frame + i * 40) * 0.05f);
            p.r += 0.07f; p.life -= 0.009f;
        }
    }
    const int sw = smoke.w, sh = smoke.h;
    memcpy(compose, smoke.px, sw * sh * 2);
    for (const Puff& p : puffs) {
        if (p.life <= 0) continue;
        int r = (int)p.r + 1;
        for (int y = max(0, (int)p.y - r); y < min(sh, (int)p.y + r + 1); ++y)
            for (int x = max(0, (int)p.x - r); x < min(sw, (int)p.x + r + 1); ++x) {
                float d = sqrtf((x - p.x) * (x - p.x) + (y - p.y) * (y - p.y)) / p.r;
                if (d >= 1.0f) continue;
                uint8_t a = (uint8_t)(110 * p.life * (1.0f - d * d));
                compose[y * sw + x] = blend565(compose[y * sw + x], 0xCE79, a);
            }
    }
    pushClipped(smoke, smoke.x, smoke.y, sw, sh);
}

static void drawWindow(uint32_t frame) {
    if (frame % 3) return;
    static float glow = 0.5f;
    glow += (random(-100, 101) / 100.0f) * 0.12f;
    glow = constrain(glow, 0.35f, 0.85f);
    for (int i = 0; i < win.w * win.h; ++i)
        compose[i] = blend565(win.px[i], 0xFE8F, (uint8_t)(glow * 170));
    pushClipped(win, win.x, win.y, win.w, win.h);
}

// --- The artist's loops --------------------------------------------------------
static std::vector<ArtLoop*>& curLoops() { return splashOn ? splashLoops : artLoops; }
static std::vector<Patch*>& curPatches() { return splashOn ? splashPatches : livePatches; }

static void freeLoop(ArtLoop* L) {
    free(L->p.px); free(L->p.fin);
    if (L->owned) for (const uint8_t* f : L->fr) free((void*)f);
    free(L->buf);
    delete L;
}

static File loopFile;                        // open while a scene has streamed loops

static void freeArtLoops() {
    for (ArtLoop* L : artLoops) freeLoop(L);
    artLoops.clear();
    if (loopFile) loopFile.close();
}

// Read a streamed loop's current frame from the card. A failed read twice means
// the card is going: the main loop then shows the splash.
static bool readStreamedFrame(ArtLoop* L) {
    const size_t fbytes = (size_t)L->p.w * L->p.h * 3;
    const uint32_t at = L->fileOff + (uint32_t)L->cur * fbytes;
    for (int tries = 0; tries < 2; ++tries)
        if (loopFile && loopFile.seek(at) && loopFile.read(L->buf, fbytes) == (int)fbytes) return true;
    cardLost = true;
    return false;
}

// One loop from its 12-byte header. Its patch buffers are allocated here; the
// frames are read by the caller (from the card) or pointed at (in flash).
static ArtLoop* newLoop(const uint8_t* hd, bool needCompose) {
    ArtLoop* L = new ArtLoop;
    L->p = {hd[0] | (hd[1] << 8), hd[2] | (hd[3] << 8), hd[4] | (hd[5] << 8), hd[6] | (hd[7] << 8), nullptr, nullptr};
    L->frames = hd[8]; L->fps = max<uint8_t>(1, hd[9]); L->mode = hd[10];
    const size_t px = (size_t)L->p.w * L->p.h;
    bool fits = L->frames && px && (!needCompose || px <= sizeof(compose) / 2) &&
                L->p.x >= 0 && L->p.y >= 0 && L->p.x + L->p.w <= W && L->p.y + L->p.h <= H;
    if (fits) {
        L->p.px = (uint16_t*)malloc(px * 2);
        L->p.fin = (uint16_t*)malloc(px * 2);
    }
    if (!fits || !L->p.px || !L->p.fin) {
        free(L->p.px); free(L->p.fin); delete L;
        return nullptr;
    }
    L->next = millis() + random(0, 1000 / L->fps);   // loops don't step together
    return L;
}

// Read /v2/loops/SLUG.lps if the card has one. A loop that doesn't fit in memory
// is left out, and the painting shows still there.
static void loadArtLoops(const String& slug) {
    freeArtLoops();
    const String path = "/v2/loops/" + slug + ".lps";
    if (!SD.exists(path)) return;             // most scenes have none (and open() would log an error)
    File f = SD.open(path);
    if (!f) return;
    char magic[4];
    int n = (f.read((uint8_t*)magic, 4) == 4 && !memcmp(magic, "LPS1", 4)) ? f.read() : 0;
    size_t ramUsed = 0;
    bool streamed = false;
    for (int i = 0; i < n; ++i) {
        uint8_t hd[12];
        if (f.read(hd, 12) != 12) break;
        const size_t bytes = (size_t)(hd[4] | (hd[5] << 8)) * (hd[6] | (hd[7] << 8)) * 3 * hd[8];
        ArtLoop* L = newLoop(hd, true);
        const size_t fbytes = L ? (size_t)L->p.w * L->p.h * 3 : 0;
        const uint32_t start = f.position();
        // Frames are held in memory, one allocation each, while the scene's total
        // stays inside RAM_FRAMES; a loop past that, or one that doesn't fit, keeps
        // one frame in memory and reads each next one from the card as it steps.
        bool ok = L != nullptr, inRam = L && ramUsed + bytes <= RAM_FRAMES;
        for (int k = 0; ok && inRam && k < L->frames; ++k) {
            uint8_t* d = (uint8_t*)malloc(fbytes);
            if (!d) { inRam = false; break; }
            L->fr.push_back(d);
            int got = f.read(d, fbytes);
            if (got != (int)fbytes && f.seek(start + k * fbytes)) got = f.read(d, fbytes);   // retry once
            ok = got == (int)fbytes;
        }
        if (ok && L && !inRam) {
            for (const uint8_t* d : L->fr) free((void*)d);
            L->fr.clear();
            L->streamed = true;
            L->fileOff = start;
            L->buf = (uint8_t*)malloc(fbytes);
            ok = L->buf && f.seek(start) && f.read(L->buf, fbytes) == (int)fbytes;
        }
        if (!ok) {
            Serial.printf("[V2] loop %d of %s left out (%u bytes, %s, largest block %u)\n", i, slug.c_str(),
                          (unsigned)bytes, !L ? "no room for its box" : "no memory or card read failed",
                          (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_8BIT));
            if (L) freeLoop(L);
            if (f.seek(start + bytes)) continue;
            break;
        }
        if (L->streamed) streamed = true; else ramUsed += bytes;
        f.seek(start + bytes);
        artLoops.push_back(L);
    }
    if (streamed) loopFile = f; else f.close();
    // The 8-bit heap is what loops, layers and snow can use; the rest is 32-bit-only RAM.
    Serial.printf("[V2] %u loop(s) for %s, 8-bit heap %u, largest block %u\n", (unsigned)artLoops.size(),
                  slug.c_str(), (unsigned)heap_caps_get_free_size(MALLOC_CAP_8BIT),
                  (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_8BIT));
}

// The splash's loops point straight at the frames in flash; only the patch
// buffers (a few KB) are in RAM.
static void initSplashLoops() {
    const uint8_t* p = V2_SPLASH_LPS;
    if (memcmp(p, "LPS1", 4)) return;
    int n = p[4];
    p += 5;
    for (int i = 0; i < n; ++i) {
        ArtLoop* L = newLoop(p, true);
        const size_t bytes = (size_t)(p[4] | (p[5] << 8)) * (p[6] | (p[7] << 8)) * 3 * p[8];
        if (L) {
            L->owned = false;
            for (int k = 0; k < L->frames; ++k) L->fr.push_back(p + 12 + (size_t)k * L->p.w * L->p.h * 3);
            splashLoops.push_back(L);
            splashPatches.push_back(&L->p);
        }
        p += 12 + bytes;
    }
}

static void freeLayers() {
    for (Layer& L : sceneLayers) for (uint8_t* r : L.rows) free(r);
    sceneLayers.clear();
}

// Read the layers an event asked for. A missing or oversized one is skipped.
static void loadLayers(const String& base, const std::vector<String>& ids) {
    freeLayers();
    for (const String& id : ids) {
        const String path = "/v2/layers/" + base + "_layer-" + id + ".lps";
        if (!SD.exists(path)) { Serial.printf("[V2] no layer %s\n", path.c_str()); continue; }
        File f = SD.open(path);
        uint8_t hd[17];
        if (!f || f.read(hd, 17) != 17 || memcmp(hd, "LPS1", 4) || hd[4] != 1) { if (f) f.close(); continue; }
        Layer L = {hd[5] | (hd[6] << 8), hd[7] | (hd[8] << 8), hd[9] | (hd[10] << 8), hd[11] | (hd[12] << 8), {}};
        bool ok = L.x + L.w <= W && L.y + L.h <= H && hd[13] == 1;
        for (int r = 0; ok && r < L.h; ++r) {        // one allocation per row: a fragmented heap still fits
            uint8_t* row = (uint8_t*)malloc(L.w * 3);
            if (row) L.rows.push_back(row);
            ok = row && f.read(row, L.w * 3) == L.w * 3;
        }
        if (ok) sceneLayers.push_back(L);
        else { for (uint8_t* r : L.rows) free(r); Serial.printf("[V2] layer %s left out\n", path.c_str()); }
        f.close();
    }
}

// Step each loop whose next frame is due, and push its box.
static void drawArtLoops() {
    const uint32_t now = millis();
    for (ArtLoop* L : curLoops()) {
        if ((int32_t)(now - L->next) < 0) continue;
        const uint32_t step = 1000 / L->fps;
        L->next = (now - L->next > 4 * step) ? now + step : L->next + step;
        ++L->tick;
        const int before = L->cur;
        switch (L->mode) {
        case 1:                                        // pingpong
            if (L->frames > 1) {
                if (L->cur + L->dir < 0 || L->cur + L->dir >= L->frames) L->dir = -L->dir;
                L->cur += L->dir;
            }
            break;
        case 2:                                        // random, never the same frame twice
            if (L->frames > 1) L->cur = (L->cur + 1 + random(L->frames - 1)) % L->frames;
            break;
        case 3: {                                      // sway: one rock every 3 seconds
            int dx = (int)lroundf(SWAY_PAD * sinf(L->tick * 6.2832f / (3.0f * L->fps)));
            if (dx == L->dx) continue;                 // nothing moved
            L->dx = dx;
            break;
        }
        case 4:                                        // flicker: wanders between 55% and 100%
            L->amp = (uint8_t)constrain((int)L->amp + (int)random(-40, 41), 140, 255);
            break;
        default:
            if (L->frames > 1) L->cur = (L->cur + 1) % L->frames;
        }
        if (L->streamed && L->cur != before && !readStreamedFrame(L)) continue;
        const Patch& p = L->p;
        for (int r = 0; r < p.h; ++r)
            for (int c = 0; c < p.w; ++c) {
                int i = r * p.w + c;
                uint16_t fc; uint8_t fa;
                compose[i] = L->at(c, r, fc, fa) ? blend565(p.px[i], fc, fa) : p.px[i];
            }
        pushClipped(p, p.x, p.y, p.w, p.h);
    }
}

// --- Snow --------------------------------------------------------------------
// Near flakes are two pixels long, bright and fast; far ones one pixel, dim and slow.
// Each frame erases every flake (the lane's finished pixels), then draws them all
// moved on, so flakes that cross on a pixel cannot leave a mark. Flakes stay off
// the overlay's pixels and stop above the reading text, as the loops do.
static bool snowWanted = false;      // the scene asks for snow (brief 24)
static int snowForce = -1;           // serial "snow on|off|auto": 1, 0, -1

static void respawnFlake(Flake& f, bool anywhere) {
    bool nearF = random(100) < 30;
    f.lane = random(SNOW_LANES);
    f.len = nearF ? (random(3) ? 2 : 3) : 1;
    f.alpha = nearF ? random(200, 241) : random(110, 180);
    f.spd = nearF ? random(30, 46) : random(14, 26);
    f.y = (int16_t)((anywhere ? random(-40, H) : random(-40, 0)) * 16);
}

// Hold the lanes while it snows, free them when it stops. Returns true when the
// state changed, so the caller renders the whole screen (which fills the lanes).
static void freeSnow() {
    if (snowFin) for (int l = 0; l < SNOW_LANES; ++l) free(snowFin[l]);
    free(snowFin); free(snowText); snowFin = nullptr; snowText = nullptr;
}

static bool setSnow(bool on) {
    if (on == (snowFin != nullptr)) return false;
    if (!on) {
        freeSnow();
        return true;
    }
    // Small allocations (480 bytes a lane): the loops leave the heap in pieces.
    snowFin = (uint16_t**)calloc(SNOW_LANES, sizeof(uint16_t*));
    snowText = (uint8_t*)calloc(SNOW_LANES * (H / 8), 1);
    bool ok = snowFin && snowText;
    int lanes = 0;
    for (int l = 0; ok && l < SNOW_LANES; ++l, ++lanes) ok = (snowFin[l] = (uint16_t*)malloc(H * 2)) != nullptr;
    if (!ok) {
        Serial.printf("[V2] no memory for snow (%d of %d lanes; 8-bit heap %u, largest block %u)\n", lanes,
                      SNOW_LANES, (unsigned)heap_caps_get_free_size(MALLOC_CAP_8BIT),
                      (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_8BIT));
        freeSnow();
        return false;
    }
    // Lanes start across the width plus the wind's drift, so the whole frame is covered.
    const int drift = (-SNOW_SLOPE_Q8 * H) >> 8;
    for (int l = 0; l < SNOW_LANES; ++l) {
        laneX0[l] = (int16_t)((l * (W + drift)) / SNOW_LANES + random(0, (W + drift) / SNOW_LANES));
        lanePh[l] = (uint8_t)random(32);
    }
    for (Flake& f : flakes) { respawnFlake(f, true); f.lastY = -1000; f.lastLen = 0; }
    Serial.printf("[V2] snow on: heap %u, max block %u\n", (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getMaxAllocHeap());
    return true;
}

static void drawSnow() {
    if (!snowFin) return;
    T->startWrite();
    for (Flake& f : flakes)              // erase: put the finished pixels back
        for (int i = 0; i < f.lastLen; ++i) {
            int y = f.lastY + i;
            if (y < 0 || y >= H) continue;
            int x = snowX(f.lane, y);
            if (x >= 0 && x < W) T->drawPixel(x, y, __builtin_bswap16(snowFin[f.lane][y]));
        }
    for (Flake& f : flakes) {
        f.y += f.spd;
        if ((f.y >> 4) >= H) respawnFlake(f, false);
        int y0 = f.y >> 4;
        f.lastY = (int16_t)y0; f.lastLen = f.len;
        for (int i = 0; i < f.len; ++i) {
            int32_t c = flakePixel(f, y0 + i);
            if (c >= 0) T->drawPixel(snowX(f.lane, y0 + i), y0 + i, (uint16_t)c);
        }
    }
    T->endWrite();
}

// --- Text ------------------------------------------------------------------
static int textWidth(const uint8_t* font, const String& s) {
    strip->loadFont(font);
    int w = strip->textWidth(s);
    strip->unloadFont();
    return w;
}

static std::vector<String> wrap(const uint8_t* font, const String& text, int width) {
    strip->loadFont(font);
    std::vector<String> lines;
    String line, word;
    auto flushWord = [&]() {
        if (!word.length()) return;
        String trial = line.length() ? line + " " + word : word;
        if (strip->textWidth(trial) <= width || !line.length()) line = trial;
        else { lines.push_back(line); line = word; }
        word = "";
    };
    for (size_t i = 0; i <= text.length(); ++i) {
        char c = i < text.length() ? text[i] : ' ';
        if (c == ' ' || c == '\n') { flushWord(); if (c == '\n' && line.length()) { lines.push_back(line); line = ""; } }
        else word += c;
    }
    if (line.length()) lines.push_back(line);
    strip->unloadFont();
    return lines;
}

static String ellipsize(const uint8_t* font, String s, int width) {
    if (textWidth(font, s) <= width) return s;
    while (s.length() > 3 && textWidth(font, s + "\xE2\x80\xA6") > width) s.remove(s.length() - 1);
    s.trim();
    return s + "\xE2\x80\xA6";
}

static String upper(const String& s) { String r = s; r.toUpperCase(); return r; }
static String upper(const std::string& s) { return upper(String(s.c_str())); }

// --- Game state ------------------------------------------------------------
enum Screen { S_SCENE, S_READ, S_CHOICE, S_OUTCOME, S_HOUSEHOLD };
static Screen screen = S_SCENE, beforeHousehold = S_SCENE;
static Snapshot snap;
static int page = 0, optPage = 0;
static String note;              // a one-line message on the choice screen ("Journey saved.")
static String lastTopKey;

static void refreshSnapshot() {
    snap = G->snapshot();
    page = 0; optPage = 0; note = "";
}

static const Location* currentStop() {
    const auto& r = G->route();
    return G->routeIndex() < r.size() ? &r[G->routeIndex()] : nullptr;
}
static int totalMiles() { return G->route().empty() ? 0 : G->route().back().milesFromStart; }
static int travelDays(int miles) {                    // as the engine counts
    int mpd = max(1, G->chapter().milesPerDay);
    return max(1, (abs(miles) + mpd - 1) / mpd);
}
static String lower(const std::string& s) { String r = s.c_str(); r.toLowerCase(); return r; }
static bool is1864() { return G->chapter().id == "1864"; }

// --- Chapters ----------------------------------------------------------------
// The 1864 journey is the world in /data/ (or built into the firmware). Earlier
// chapters each have a folder with its own chapter.txt; the title offers those on the
// card, and an ending offers the next one, carrying the chapter's flags forward.
struct ChapterDef { const char* id; const char* dir; const char* label; };
static const ChapterDef CHAPTERS[] = {
    {"prologue",  "/data/ch0-prologue/",  "1836: Cache la Poudre"},
    {"interlude", "/data/ch1-interlude/", "1844: The Claim"},
    {"colona",    "/data/ch2-colona/",    "1858: Colona"},
    {"road",      "/data/ch3-road/",      "1861: The Road"},
    {"high-water", "/data/ch4-high-water/", "1863: High Water"},
    {"postlog",   "/data/ch5-postlog/",   "1864: The Door"},
    {"1864",      "/data/",               "1864: High Water"},
};
static const int N_CHAPTERS = sizeof CHAPTERS / sizeof CHAPTERS[0];
static const char* chapterDir = "/data/";      // the folder of the chapter being loaded

static std::string readSD(const String& path) {
    File f = SD.open(path);
    if (!f) return std::string();
    std::string out;
    out.reserve(f.size());
    uint8_t buf[256];
    int n;
    while ((n = f.read(buf, sizeof buf)) > 0) out.append((const char*)buf, n);
    f.close();
    return out;
}

static int chapterIndex(const std::string& id) {
    for (int i = 0; i < N_CHAPTERS; ++i) if (id == CHAPTERS[i].id) return i;
    return N_CHAPTERS - 1;
}
// The last entry is the original 1864 game in /data/ (or built in). It still gives the
// title screen its world, but Part Three replaces it on the menu when it is on the card.
static bool hasChapter(int i) {
    if (i == N_CHAPTERS - 1) return !SD.exists(String(CHAPTERS[chapterIndex("high-water")].dir) + "chapter.txt");
    return SD.exists(String(CHAPTERS[i].dir) + "chapter.txt");
}
static bool hasEarlierChapters() {
    for (int i = 0; i + 1 < N_CHAPTERS; ++i) if (hasChapter(i)) return true;
    return false;
}
static int nextChapter() {                     // the next chapter on the card after this one, or -1
    for (int i = chapterIndex(G->chapter().id) + 1; i < N_CHAPTERS; ++i) if (hasChapter(i)) return i;
    return -1;
}

static bool loadChapterWorld(const std::string& id) {
    bool ok;
    std::string err;
    // Room for the new chapter: parsing its files needs tens of KB, and the scene's
    // loops, layers and snow can hold as much again. The next scene opens them anew.
    freeArtLoops();
    freeLayers();
    livePatches.clear();
    setSnow(false);
    if (bgFile) bgFile.close();
    sceneSlug = ""; sceneBase = ""; scenePath = "";
    G->unloadWorld();                       // room for the new one
    if (id != "1864") {
        chapterDir = CHAPTERS[chapterIndex(id)].dir;
        String d = chapterDir;
        auto reader = [](const std::string& path) { return readSD(String(chapterDir) + path.c_str()); };
        ok = G->loadFromText(readSD(d + "locations.csv"), readSD(d + "events.csv"), readSD(d + "trades.csv"), reader, &err) &&
             G->loadChapter(readSD(d + "chapter.txt"), &err);
    } else {
        auto reader = [](const std::string& path) { return readSD(String("/data/") + path.c_str()); };
        ok = G->loadFromText(readSD("/data/locations.csv"), readSD("/data/events.csv"), readSD("/data/trades.csv"), reader, &err);
        if (!ok) ok = G->loadEmbeddedWorld();       // old or missing card data: the built-in story
    }
    Serial.printf("[V2] chapter %s %s %s, heap %u\n", id.c_str(), ok ? "loaded" : "FAILED", err.c_str(),
                  (unsigned)ESP.getFreeHeap());
    return ok;
}

static bool saveGame() {
    SD.mkdir("/saves");
    File f = SD.open(SAVE_PATH, FILE_WRITE);
    if (!f) return false;
    std::string s = G->serializeSave();
    size_t n = f.write((const uint8_t*)s.data(), s.size());
    f.close();
    return n == s.size();
}

static bool loadGame() {
    std::string t = readSD(SAVE_PATH);
    if (t.empty()) return false;
    std::string id = GameEngine::chapterOfSave(t);    // load the save's own chapter first
    if (G->chapter().id != id && !loadChapterWorld(id)) return false;
    return G->loadSaveText(t);
}

// Which painting goes with what the engine is showing.
static String sceneForStop(const std::string& id) {
    if (id == "laporte") return "02-laporte";
    if (id == "canyon_mouth") return "04-canyon";
    if (id == "council_tree") return "06-council-tree";
    if (id == "virginia_dale") return "08-virginia-dale";
    if (id == "mason_claim") return "10-mason-claim";
    if (id == "fort_collins") return "12-fort-collins";
    return "02-laporte";
}

// An image field is either a v1 art path ("art/janis.png", mapped below) or
// "v2:SLUG|FALLBACK": the new painting if it is on the card, else an existing one.
// wantedSlug keeps the painting asked for, so its weather shows even over a fallback.
static String wantedSlug;
static String sceneForImage(const std::string& img) {
    if (img.rfind("v2:", 0) == 0) {
        String v = img.c_str() + 3;
        int bar = v.indexOf('|');
        String want = bar < 0 ? v : v.substring(0, bar), fallback = bar < 0 ? String() : v.substring(bar + 1);
        wantedSlug = want;
        int plus = want.indexOf('+');                  // layers go with the new painting only
        String base = plus < 0 ? want : want.substring(0, plus);
        if (!fallback.length() || SD.exists("/v2/scenes/" + base + ".raw")) return want;
        return fallback;
    }
    static const struct { const char* key; const char* slug; } byImage[] = {
        {"janis", "03-janis"}, {"willow", "05-willow"}, {"friday", "07-friday"},
        {"virginia.png", "09-virginia"}, {"mason.png", "11-mason"}, {"map_table", "14-map"},
        {"old_point", "15-stone-point"}, {"trail_road", "16-trail"}, {"river_ford", "17-ford"},
        {"high_water", "18-high-water"}, {"night_camp", "19-night-camp"}, {"title", "01-cover"},
        {"laporte", "02-laporte"}, {"canyon_mouth", "04-canyon"}, {"council_tree", "06-council-tree"},
        {"virginia_dale", "08-virginia-dale"}, {"mason_claim", "10-mason-claim"}, {"fort_collins", "12-fort-collins"},
    };
    for (const auto& m : byImage)
        if (img.find(m.key) != std::string::npos) return m.slug;
    return String();
}

static String sceneFor(const Snapshot& s) {
    wantedSlug = "";
    if (s.mode == GameMode::TITLE) return "01-cover";
    String slug;
    if (s.mode == GameMode::TRAVEL || s.mode == GameMode::TRADE) {
        const Location* l = currentStop();
        if (l) slug = sceneForImage(l->image);
        return slug.length() ? slug : sceneForStop(s.locationId);
    }
    if (s.headline == "A Map With Blanks" || s.headline == "The Survey") return "13-ames";
    slug = sceneForImage(s.imagePath);
    if (slug.length()) return slug;
    if (s.mode == GameMode::VICTORY) return "12-fort-collins";
    if (s.mode == GameMode::GAME_OVER) return "19-night-camp";
    return sceneForStop(s.locationId);
}

// slug is the painting, then any layers it should show: "22-p-beaver-meadow+arapaho-camp".
static bool openScene(const String& slug) {
    snowWanted = wantedSlug.startsWith("24-p-cache") ||    // brief 24: the snowstorm at the cache
                 wantedSlug.startsWith("58-x-laporte-winter"); // brief 58: Laporte, winter 1865
    bool snowChanged = setSnow(snowForce >= 0 ? snowForce == 1 : snowWanted);
    if (slug == sceneSlug && bgFile && !snowChanged) return false;
    int plus = slug.indexOf('+');
    String base = plus < 0 ? slug : slug.substring(0, plus);
    // A painting with its layers is normally a scene of its own on the card
    // ("SLUG+ID.raw", made by import_art.py), so the layers cost no memory. Only
    // when that file is missing are the layers blended in as the painting is read.
    std::vector<String> layerIds;
    String path = "/v2/scenes/" + slug + ".raw";
    if (plus >= 0 && !SD.exists(path)) {
        path = "/v2/scenes/" + base + ".raw";
        for (int at = plus; at >= 0;) {
            int nx = slug.indexOf('+', at + 1);
            layerIds.push_back(slug.substring(at + 1, nx < 0 ? slug.length() : nx));
            at = nx;
        }
    }
    loadLayers(base, layerIds);
    sceneSlug = slug;
    if (path != scenePath || !bgFile || snowChanged) {
        if (bgFile) bgFile.close();
        scenePath = path;
        bgFile = SD.open(path);
        if (!bgFile || bgFile.size() != (uint32_t)W * H * 2)
            Serial.printf("[V2] scene missing or wrong size: %s\n", path.c_str());
    }
    if (base == sceneBase && !snowChanged) return true;   // same painting: keep its loops running
    sceneBase = base;
    loopsOn = base == "02-laporte";
    if (loopsOn) initBirds();
    loadArtLoops(base);
    livePatches.clear();
    if (loopsOn) livePatches.assign(std::begin(patches), std::end(patches));
    for (ArtLoop* L : artLoops) livePatches.push_back(&L->p);
    return true;
}

// --- Options on the choice screen ------------------------------------------
enum { O_START = -1, O_LOAD = -2, O_TRAVEL = -3, O_TRADE = -4, O_CAMP = -5, O_SAVE = -6, O_MORE = -7,
       O_NEXT_CHAPTER = -8, O_TITLE = -10, O_CHAPTER = -20 /* O_CHAPTER - i begins chapter i */ };
struct Opt { String label; int code; };
static std::vector<Opt> shownOpts;

static std::vector<Opt> options() {
    std::vector<Opt> o;
    switch (snap.mode) {
    case GameMode::TITLE:
        if (hasEarlierChapters()) {
            for (int i = 0; i < N_CHAPTERS; ++i)
                if (hasChapter(i)) o.push_back({String("Begin in ") + CHAPTERS[i].label, O_CHAPTER - i});
            o.push_back({"Load the saved journey", O_LOAD});
        } else
            o = {{"Begin the journey", O_CHAPTER - (N_CHAPTERS - 1)}, {"Load the saved journey", O_LOAD}};
        break;
    case GameMode::TRAVEL: {
        const auto& r = G->route();
        size_t i = G->routeIndex();
        if (i + 1 < r.size())
            o.push_back({"Travel on to " + String(r[i + 1].name.c_str()) + ", " +
                         (r[i + 1].milesFromStart - r[i].milesFromStart) + " miles", O_TRAVEL});
        if (i < r.size() && r[i].hasTradingPost) o.push_back({"Trade at the post", O_TRADE});
        o.push_back({"Make camp", O_CAMP});
        o.push_back({"Save the journey", O_SAVE});
        break;
    }
    case GameMode::CAMP:
        o = {{"Rest a day", 0},
             {"Hunt (" + String(G->chapter().huntAmmo) + " " + lower(G->chapter().nameAmmo) + ")", 1},
             {"Load the saved journey", O_LOAD}, {"Break camp", 3}};
        break;
    case GameMode::EVENT:
    case GameMode::TRADE:
        for (size_t i = 0; i < snap.optionLabels.size(); ++i) o.push_back({snap.optionLabels[i].c_str(), (int)i});
        break;
    case GameMode::RESULT:
        o = {{"Continue", 0}};
        break;
    case GameMode::VICTORY:
        if (nextChapter() >= 0)
            o = {{String("Go on to ") + CHAPTERS[nextChapter()].label, O_NEXT_CHAPTER}, {"Play this chapter again", O_START}};
        else o = {{"Begin a new journey", O_START}};
        o.push_back({"Return to the title", O_TITLE});
        break;
    case GameMode::GAME_OVER:
        o = {{"Try again", O_START}, {"Load the saved journey", O_LOAD}, {"Return to the title", O_TITLE}};
        break;
    }
    return o;
}

// The line between the question and the choices, or "" for none.
static String choiceNote() {
    if (note.length()) return note;
    const Resources& r = snap.resources;
    switch (snap.mode) {
    case GameMode::TRADE: {
        String n = String(r.tradeGoods) + " " + lower(G->chapter().nameTrade) + " to spend.";
        if (snap.footer != "Choose a trade.") n = String(snap.footer.c_str()) + " " + n;
        return n;
    }
    case GameMode::CAMP:
        if (snap.footer != "Camp.") return snap.footer.c_str();
        return String(G->chapter().nameFood.c_str()) + " " + String(r.food) + ", " + lower(G->chapter().nameAmmo) + " " +
               String(r.ammunition) + ", " + lower(G->chapter().nameHealth) + " " + String(r.health) + "%.";
    case GameMode::TRAVEL:
        if (!snap.travelNote.empty()) return String(snap.travelNote.c_str()) + ".";
        return "";
    default: return "";
    }
}

// --- Screens ---------------------------------------------------------------
// The top line: "LAPORTE — MAY 12" on the left, SUPPLIES and MAP on the right.
static void addTopBar() {
    const int y = 17;
    int right = W - M;
    if (snap.mode == GameMode::TITLE) {
        opText(FONT_LABEL, "CACHE LA POUDRE", M, y, C_WHITE);
        opText(FONT_LABEL, hasEarlierChapters() ? "1836 TO TODAY" : "1864", W - M, y, C_DIM, TR_DATUM);
        return;
    }
    if (screen == S_HOUSEHOLD) {
        opText(FONT_LABEL, "CLOSE", right, y, C_WHITE, TR_DATUM);
        right -= textWidth(FONT_LABEL, "CLOSE");
        hits.push_back({right - 12, 0, W - right + 12, 40, A_CLOSE_HOUSEHOLD, 0, false});
    } else {
        int mw = textWidth(FONT_LABEL, "MAP");
        opText(FONT_LABEL, "MAP", right, y, C_WHITE, TR_DATUM);
        hits.push_back({right - mw - 10, 0, W - (right - mw - 10), 40, A_MAP, 0, false});
        right -= mw + 16;
        int sw = textWidth(FONT_LABEL, "SUPPLIES");
        opText(FONT_LABEL, "SUPPLIES", right, y, C_WHITE, TR_DATUM);
        hits.push_back({right - sw - 6, 0, sw + 12, 40, A_HOUSEHOLD, 0, false});
        right -= sw;
    }
    String date = snap.dateLabel.c_str();
    int comma = date.indexOf(',');
    if (comma > 0 && is1864()) date = date.substring(0, comma);   // other chapters cross a new year
    // Place on the first line, date under it, so long names never squeeze the date.
    opText(FONT_LABEL, ellipsize(FONT_LABEL, upper(snap.locationName), right - M - 12), M, y, C_WHITE);
    if (screen != S_HOUSEHOLD) opText(FONT_LABEL, upper(date), M, y + 15, C_TEXT);   // the household shows the day
}

// A text action on the right edge with an arrow ("DECIDE ->"), above a hairline.
static void addTextAction(const String& label, int top, Action act) {
    opFill(M, top, W - 2 * M, 1, C_WHITE, A_RULE);
    int tw = textWidth(FONT_LABEL, label);
    int ax = W - M - 15, ay = top + ROW_H / 2;
    opText(FONT_LABEL, label, ax - 7, ay, C_WHITE, MR_DATUM);
    opArrow(ax, ay, 15, C_WHITE);
    hits.push_back({ax - 7 - tw - 12, top + 1, W - (ax - 7 - tw - 12), ROW_H, act, 0, true});
}

// The solid white primary button, bottom right.
static void addPrimaryButton(const String& label, int top, Action act) {
    int bw = textWidth(FONT_LABEL, label) + 40, bx = W - M - bw;
    opFill(bx, top, bw, ROW_H, C_WHITE, 255);
    opText(FONT_LABEL, label, bx + bw / 2 + 1, top + ROW_H / 2, C_BLACK, MC_DATUM);
    hits.push_back({bx, top, bw, ROW_H, act, 0, true});
}

static void setReadingScrim(int contentTop) {
    scrim.top = max(0, contentTop - 50);
    scrim.ramp = scrim.top + (H - scrim.top) * 3 / 10;
    scrim.a1 = 0.80f; scrim.a2 = 0.92f;
}

static String decideLabel() {
    switch (snap.mode) {
    case GameMode::EVENT: return "DECIDE";
    case GameMode::TITLE: return "BEGIN";
    case GameMode::TRAVEL: return "WHAT NEXT";
    default: return "CHOOSE";
    }
}

// Inventory bars use the starting allotment, while condition bars use 100%.
// Empty stock leaves a dim silhouette. A cap mark shows stock above its starting level.
static void householdGauge(int x, int y, int w, int value, int scale, uint16_t color) {
    constexpr int gaps = 4, segments = gaps + 1;
    const int filled = (int)((int64_t)constrain(value, 0, scale) * (w - gaps) / scale);
    for (int i = 0, drawn = 0; i < segments; ++i) {
        const int next = (w - gaps) * (i + 1) / segments;
        const int span = next - drawn;
        opFill(x + drawn + i, y, span, 3, C_WHITE, 42);
        const int ink = constrain(filled - drawn, 0, span);
        if (ink) opFill(x + drawn + i, y, ink, 3, color, 255);
        drawn = next;
    }
    if (value > scale) opFill(x + w + 2, y - 1, 2, 5, color, 255);
}

struct HouseholdStyle {
    const char* id;
    uint16_t accent;
    const uint8_t* food;
    const uint8_t* ammunition;
    const uint8_t* medicine;
    const uint8_t* goods;
};

static const HouseholdStyle& householdStyle(const std::string& id) {
    using namespace household_art;
    static const HouseholdStyle styles[] = {
        {"prologue",   0xD5AD, meat,         horn,           remedies, plews},
        {"interlude",  0xB64F, saddlebag,    horn,           remedies, robe},
        {"colona",     0xE5B0, flour,        packets,        chest,    bolts},
        {"road",       0xD5EE, flour,        packets,        chest,    crate},
        {"high-water", 0x9DB1, flour,        packets,        chest,    keg},
        {"postlog",    0xCCCD, saddlebag,    packets,        remedies, crate},
        {"1864",       0x9DB1, flour,        packets,        chest,    keg},
    };
    for (const auto& style : styles) if (id == style.id) return style;
    return styles[sizeof styles / sizeof styles[0] - 1];
}

static void buildHousehold() {
    scrim.top = 0; scrim.ramp = 56; scrim.a1 = 0.74f; scrim.a2 = 0.87f;
    textTop = 0;
    const Resources& r = snap.resources;
    const Location* l = currentStop();
    const Chapter& c = G->chapter();
    const auto& style = householdStyle(c.id);
    const uint16_t warm = style.accent;
    opText(FONT_TITLE, "Household", M, 32, C_WHITE);
    opText(FONT_LABEL, "DAY " + String(snap.day), W - M, 34, C_TEXT, TR_DATUM);
    opText(FONT_LABEL, String(l ? l->milesFromStart : 0) + " / " + String(totalMiles()) + " MI",
           W - M, 47, C_DIM, TR_DATUM);
    opFill(M, 60, W - 2*M, 1, warm, 136);
    opText(FONT_LABEL, "STOCK", M, 64, warm);

    struct Cell { String name; int value; int limit; int low; const uint8_t* art; const char* unit; };
    const Cell stock[] = {
        {c.nameFood.c_str(), r.food, max(1, c.start.food), 25, style.food, is1864() ? " lb" : ""},
        {c.nameAmmo.c_str(), r.ammunition, max(1, c.start.ammunition), 3, style.ammunition, ""},
        {c.nameMedicine.c_str(), r.medicine, max(1, c.start.medicine), 0, style.medicine, ""},
        {c.nameTrade.c_str(), r.tradeGoods, c.start.tradeGoods > 0 ? c.start.tradeGoods : 10,
         is1864() ? 0 : -1, style.goods, ""},
    };
    const int stockWidth = (W - 2*M) / 4;
    for (int i = 0; i < 4; ++i) {
        const Cell& cell = stock[i];
        const int x = M + i*stockWidth;
        const int middle = x + stockWidth/2;
        const uint16_t color = cell.value <= cell.low ? C_WARN : warm;
        opIcon(middle - household_art::W/2, 77, cell.art, cell.value > 0 ? 255 : 75);
        const String label = upper(cell.name);
        const bool compact = textWidth(FONT_LABEL, label) > stockWidth - 5;
        const uint8_t* font = compact ? FONT_BODY : FONT_LABEL;
        opText(font, ellipsize(font, compact ? cell.name : label, stockWidth - 5), middle,
               compact ? 112 : 114, C_TEXT, TC_DATUM);
        opText(FONT_QUOTE, String(cell.value) + cell.unit, middle, 126,
               cell.value <= cell.low ? C_WARN : C_WHITE, TC_DATUM);
        householdGauge(x + 8, 147, stockWidth - 18, cell.value, cell.limit, color);
    }

    using namespace household_art;
    const Cell condition[] = {
        {upper(c.nameHorses), r.horseCondition, 100, 30, c.nameHorses == "Oxen" ? ox : horse, "%"},
        {upper(c.nameHealth), r.health, 100, 30, bandage, "%"},
        {upper(c.nameMorale), r.morale, 100, 30, mug, "%"},
    };
    const int col = (W - 2*M) / 3;
    opFill(M, 156, W - 2*M, 1, warm, 96);
    for (int i = 0; i < 3; ++i) {
        const Cell& cell = condition[i];
        const int x = M + i*col;
        opIcon(x - 2, 159, cell.art, 212);
        opText(FONT_LABEL, ellipsize(FONT_LABEL, cell.name, col - 37), x + 38, 161, C_TEXT);
        opText(FONT_BODY, String(cell.value) + cell.unit, x + 38, 173,
               cell.value <= cell.low ? C_WARN : C_WHITE);
        householdGauge(x + 38, 192, col - 46, cell.value, cell.limit, cell.value <= cell.low ? C_WARN : warm);
    }

    opFill(M, 202, W - 2*M, 1, warm, 136);
    const struct { String name; const std::string& value; } people[] = {
        {upper(c.repA), snap.reputationSummaryJanis}, {upper(c.repB), snap.reputationSummaryFriday},
        {upper(c.repC), snap.reputationSummaryMason},
    };
    for (int i = 0; i < 3; ++i) {
        const int x = M + i*col;
        opText(FONT_LABEL, ellipsize(FONT_LABEL, people[i].name, col - 4), x, 208, warm);
        opText(FONT_BODY, ellipsize(FONT_BODY, people[i].value.c_str(), col - 4), x, 221, C_WHITE);
    }
    hits.push_back({0, 40, W, H - 40, A_CLOSE_HOUSEHOLD, 0, false});
}

static void buildScreen() {
    ops.clear(); hits.clear(); pressedHit = -1;
    addTopBar();
    if (screen == S_HOUSEHOLD) { buildHousehold(); return; }
    const int textW = W - 2 * M;

    if (screen == S_SCENE) {
        scrim.top = scrim.ramp = 145; scrim.a1 = 0.0f; scrim.a2 = 0.85f;
        String head = snap.mode == GameMode::TITLE ? String("Poudre Trail") : String(snap.headline.c_str());
        auto title = wrap(FONT_TITLE, head, textW);
        if (title.size() > 2) title.resize(2);
        int ly = H - 20;
        opFill(M, ly, 20, 1, C_WHITE, 255);
        opText(FONT_LABEL, "TAP TO READ", M + 27, ly, C_TEXT, ML_DATUM);
        opText(FONT_LABEL, "HOLD TO VIEW", W - M, ly, C_DIM, MR_DATUM);
        int ty = ly - 12 - (int)title.size() * LH_TITLE;
        for (size_t i = 0; i < title.size(); ++i) opText(FONT_TITLE, title[i], M, ty + i * LH_TITLE, C_WHITE);
        textTop = ty - 2;
        if (!snap.travelNote.empty()) {  // what the road just cost
            auto tn = wrap(FONT_LABEL, upper(String(snap.travelNote.c_str())), textW);
            if (tn.size() > 2) tn.resize(2);
            int ny = ty - 8 - (int)tn.size() * 14;
            for (size_t i = 0; i < tn.size(); ++i) opText(FONT_LABEL, tn[i], M, ny + i * 14, C_TEXT);
            textTop = ny - 2;
            scrim.top = ny - 26; scrim.ramp = ny - 4; scrim.a1 = 0.55f;   // dark enough to read over sky
        }
        hits.push_back({0, 40, W, H - 40, A_READ, 0, false});
        return;
    }

    if (screen == S_READ || screen == S_OUTCOME) {
        bool outcome = screen == S_OUTCOME;
        const uint8_t* bodyFont = outcome ? FONT_QUOTE : FONT_BODY;
        const int lh = outcome ? LH_QUOTE : LH_BODY;
        String body = snap.body.c_str();
        // What the choice did, under the story: supplies, standing, time, and whether
        // something later will remember it. The engine also appends a one-line summary
        // to the text (for v1); that line is taken off and replaced by these.
        std::vector<String> deltas;
        int brightFrom = -1;             // index of the "remembered" line, drawn brighter
        int nl = body.lastIndexOf('\n');
        bool summaryLine = outcome && nl > 0 && (body.indexOf('+', nl) > 0 || body.indexOf('-', nl) > 0);
        bool structured = outcome && (snap.outcomeSupplies.size() || snap.outcomeStanding.size() ||
                                      snap.outcomeTime.size() || snap.outcomeRemembered);
        if (structured) {
            for (const std::string* part : {&snap.outcomeSupplies, &snap.outcomeStanding, &snap.outcomeTime})
                if (!part->empty())
                    for (const String& l : wrap(FONT_LABEL, upper(String(part->c_str())), textW)) deltas.push_back(l);
            if (snap.outcomeRemembered) { brightFrom = deltas.size(); deltas.push_back("THIS WILL BE REMEMBERED"); }
        } else if (summaryLine) {
            deltas = wrap(FONT_LABEL, upper(body.substring(nl + 1)), textW);
        }
        if (summaryLine) body = body.substring(0, nl);
        if (snap.mode == GameMode::TITLE && hasEarlierChapters())
            body = "The Cache la Poudre, from 1836 to today. Begin as a boy on his father's trapping party in 1836; "
                   "staking a claim in 1844; founding Colona in 1858; on the stage road in 1861; "
                   "at Laporte in 1863, the winter before the river rises; or in 1864, as the door closes.";
        auto lines = wrap(bodyFont, body, textW);
        const int deltaH = deltas.size() * 15 + (deltas.empty() ? 0 : 4);
        const int actionTop = H - 10 - ROW_H;
        const int titleH = outcome ? 0 : LH_TITLE + 6;
        const int maxLines = max(1, (actionTop - 8 - titleH - deltaH - 44) / lh);
        int pages = max(1, ((int)lines.size() + maxLines - 1) / maxLines);
        if (page >= pages) page = 0;
        int first = page * maxLines, n = min(maxLines, (int)lines.size() - first);
        int by = actionTop - 8 - deltaH - n * lh;
        for (int i = 0; i < n; ++i) opText(bodyFont, lines[first + i], M, by + i * lh, outcome ? C_WHITE : C_TEXT);
        if (page + 1 >= pages)           // the changes show with the last page of the story
            for (size_t i = 0; i < deltas.size(); ++i)
                opText(FONT_LABEL, deltas[i], M, actionTop - 8 - deltaH + 4 + i * 15,
                       (int)i == brightFrom ? C_WHITE : C_DIM);
        int top = by;
        if (!outcome) {
            top = by - titleH;
            String head = snap.mode == GameMode::TITLE ? String("Poudre Trail") : String(snap.headline.c_str());
            opText(FONT_TITLE, ellipsize(FONT_TITLE, head, textW), M, top, C_WHITE);
        }
        bool more = page + 1 < pages;
        if (outcome) {
            opFill(M, actionTop - 5, W - 2 * M, 1, C_WHITE, A_RULE);
            addPrimaryButton(more ? "MORE" : "CONTINUE", actionTop, more ? A_MORE : A_CONTINUE);
        } else {
            addTextAction(more ? "MORE" : (options().empty() ? "CONTINUE" : decideLabel()), actionTop,
                          more ? A_MORE : A_DECIDE);
            hits.push_back({0, 40, W, top - 40, A_SCENE, 0, false});     // tap the painting to go back
        }
        if (pages > 1) {
            String pg = String(page + 1) + " / " + pages;
            opText(FONT_LABEL, pg, M, actionTop + ROW_H / 2, C_DIM, ML_DATUM);
        }
        setReadingScrim(top);
        textTop = top - 2;
        return;
    }

    // S_CHOICE: a numbered list separated by hairlines, four at most per page.
    auto all = options();
    String noteText = choiceNote();
    shownOpts.clear();
    if (all.size() <= 4) shownOpts = all;
    else {
        const int per = 3, pages = ((int)all.size() + per - 1) / per;
        if (optPage >= pages) optPage = 0;
        for (int i = optPage * per; i < min((int)all.size(), optPage * per + per); ++i) shownOpts.push_back(all[i]);
        shownOpts.push_back({"More choices (" + String(optPage + 1) + " of " + pages + ")", O_MORE});
    }
    const int n = shownOpts.size();
    const int rowH = (noteText.length() && n == 4) ? 34 : ROW_H;
    const int rowsTop = H - 6 - n * rowH;
    const int numW = 22;
    for (int i = 0; i < n; ++i) {
        int ry = rowsTop + i * rowH;
        opFill(M, ry, W - 2 * M, 1, C_WHITE, A_RULE);
        String num = shownOpts[i].code == O_MORE ? String("+") : String(i + 1);
        opText(FONT_QUOTE, num, M, ry + rowH / 2 + 1, C_DIM, ML_DATUM);
        auto l = wrap(FONT_BODY, shownOpts[i].label, textW - numW);
        if (l.size() == 1) {
            opText(FONT_BODY, l[0], M + numW, ry + rowH / 2, C_WHITE, ML_DATUM);
        } else {
            if (l.size() > 2) { l[1] = ellipsize(FONT_BODY, l[1] + " " + l[2], textW - numW); l.resize(2); }
            opText(FONT_BODY, l[0], M + numW, ry + rowH / 2 - 8, C_WHITE, ML_DATUM);
            opText(FONT_BODY, l[1], M + numW, ry + rowH / 2 + 8, C_WHITE, ML_DATUM);
        }
        hits.push_back({0, ry + 1, W, rowH - 1, A_CHOOSE, i, true});
    }
    opFill(M, rowsTop + n * rowH, W - 2 * M, 1, C_WHITE, A_RULE);
    int top = rowsTop - 6;
    if (noteText.length()) {
        auto nl = wrap(FONT_BODY, noteText, textW);
        if (nl.size() > 2) { nl[1] = ellipsize(FONT_BODY, nl[1] + " " + nl[2], textW); nl.resize(2); }
        if (n == 4 && nl.size() > 1) nl.resize(1), nl[0] = ellipsize(FONT_BODY, noteText, textW);
        top -= (int)nl.size() * LH_BODY;
        for (size_t i = 0; i < nl.size(); ++i) opText(FONT_BODY, nl[i], M, top + i * LH_BODY, C_DIM);
        top -= 4;
    }
    String q;
    switch (snap.mode) {
    case GameMode::EVENT:  q = "What do you do?"; break;
    case GameMode::TRAVEL: q = "What next?"; break;
    case GameMode::TRADE:  q = "Trading Post"; break;
    case GameMode::CAMP:   q = "Camp"; break;
    case GameMode::TITLE:  q = "Poudre Trail"; break;
    default:               q = snap.headline.c_str(); break;
    }
    top -= LH_TITLE;
    opText(FONT_TITLE, ellipsize(FONT_TITLE, q, textW), M, top, C_WHITE);
    if (snap.mode == GameMode::EVENT || snap.mode == GameMode::TRAVEL || snap.mode == GameMode::TITLE ||
        snap.mode == GameMode::VICTORY || snap.mode == GameMode::GAME_OVER)
        hits.push_back({0, 40, W, max(0, top - 40), A_BACK_READ, 0, false});
    setReadingScrim(top);
    textTop = top - 2;
}

static int dirtyTop() {
    int t = min(scrim.top, H);
    for (const Op& o : ops) if (o.y0 > TOP_SCRIM_H) t = min(t, o.y0);
    return t;
}

static const char* screenName(Screen s) {
    static const char* n[] = {"scene", "read", "choice", "outcome", "household"};
    return n[s];
}
static const char* modeName(GameMode m) {
    static const char* n[] = {"title", "travel", "event", "result", "trade", "camp", "victory", "game-over"};
    return n[(int)m];
}

static void show(Screen s) {
    uint32_t t0 = millis();
    int oldTop = dirtyTop();
    screen = s;
    snowShown = s != S_HOUSEHOLD;
    bool newScene = openScene(screen == S_HOUSEHOLD ? sceneSlug : sceneFor(snap));
    buildScreen();
    int top = min(oldTop, dirtyTop());
    String key = String(snap.locationName.c_str()) + snap.dateLabel.c_str() + (int)snap.mode + (int)(screen == S_HOUSEHOLD);
    if (newScene || key != lastTopKey) { top = 0; lastTopKey = key; }
    else renderRows(0, TOP_SCRIM_H);       // label rows are cheap
    uint32_t ms = renderRows(top, H);
    Serial.printf("[V2] %s/%s %s page %d: rows %d-%d in %u ms (total %u ms)\n", modeName(snap.mode),
                  screenName(s), sceneSlug.c_str(), page, top, H, (unsigned)ms, (unsigned)(millis() - t0));
}

// Show the first screen for whatever the engine is doing now. `arrived` is true
// after travel, a new game or a load, when a stop should open on its painting.
static void enterMode(bool arrived) {
    switch (snap.mode) {
    case GameMode::RESULT: show(S_OUTCOME); break;
    case GameMode::TRADE:
    case GameMode::CAMP:   show(S_CHOICE); break;
    case GameMode::TRAVEL: show(arrived ? S_SCENE : S_CHOICE); break;
    default:               show(S_SCENE); break;
    }
}

static void setPressed(int idx) {
    int old = pressedHit;
    if (old == idx) return;
    // Pressed state is a translucent white fill under the target, drawn first so text stays on top.
    auto apply = [&](int i, bool on) {
        if (i < 0) return;
        const Hit& h = hits[i];
        if (on) {
            bool solid = false;
            for (const Op& o : ops) if (o.kind == OP_FILL && o.alpha == 255 && o.x == h.x && o.y == h.y) solid = true;
            ops.insert(ops.begin(), {OP_FILL, nullptr, "", h.x, h.y, h.w, h.h, solid ? (uint16_t)0x0000 : C_WHITE,
                                     (uint8_t)(solid ? 0 : A_PRESS), 0, h.y, h.y + h.h});
            if (solid)   // white button: dim it to grey instead
                for (Op& o : ops) if (o.kind == OP_FILL && o.alpha == 255 && o.x == h.x && o.y == h.y) o.color = 0xBDF7;
        } else {
            for (size_t k = 0; k < ops.size(); ++k)
                if (ops[k].kind == OP_FILL && ops[k].x == h.x && ops[k].y == h.y && ops[k].w == h.w &&
                    ops[k].h == h.h && (ops[k].alpha == A_PRESS || ops[k].alpha == 0)) { ops.erase(ops.begin() + k); break; }
            for (Op& o : ops) if (o.kind == OP_FILL && o.alpha == 255 && o.x == h.x && o.y == h.y) o.color = C_WHITE;
        }
        renderRows(h.y, h.y + h.h);
    };
    apply(old, false);
    pressedHit = idx;
    apply(idx, true);
}

// --- Journey map -------------------------------------------------------------
// Stop positions on the 1280x960 master, from the location percentages and the
// accepted map's placement rectangle (20,45)-(300,220) on the 320x240 screen.
static float masterX(int pct) { return 4.0f * (20.0f + constrain(pct, 0, 100) * 2.8f); }
static float masterY(int pct) { return 4.0f * (45.0f + constrain(pct, 0, 100) * 1.75f); }

static bool mapVisible = false;
static int mz = 1, mox = 0, moy = 0;      // zoom (1, 2, 4) and window origin in that level's pixels
static int msel = -1;                     // selected stop, -1 for none
static constexpr int HEADER_H = 22, SHEET_H = 96;
static int sheetY = H - SHEET_H;          // the travel sheet sits at the bottom, or the top when
                                          // the selected stop is in the lower half

struct MapStop { int x, y; bool onScreen; int lx, ly, lw, lh; bool label; };
static std::vector<MapStop> mstops;
static std::vector<Hit> mhits;

static const uint8_t* mapFont() { return mz == 1 ? FONT_BODY : mz == 2 ? FONT_QUOTE : FONT_TITLE; }
static int dotR()  { return mz == 1 ? 3 : mz == 2 ? 4 : 6; }
static int lineT() { return mz == 1 ? 2 : mz == 2 ? 3 : 4; }
static int pinR()  { return mz == 1 ? 5 : mz == 2 ? 6 : 8; }

static void clampMap() {
    mox = constrain(mox, 0, W * mz - W);
    moy = constrain(moy, 0, H * mz - H);
}

struct Rect { int x, y, w, h; };
static int overlap(const Rect& a, const Rect& b) {
    int w = min(a.x + a.w, b.x + b.w) - max(a.x, b.x), h = min(a.y + a.h, b.y + b.h) - max(a.y, b.y);
    return (w > 0 && h > 0) ? w * h : 0;
}

// Where the travel sheet would take you if you set out toward stop `target`.
struct Leg { bool ok; int next; int miles; String why; };
static Leg legToward(int target) {
    const auto& r = G->route();
    int cur = (int)G->routeIndex();
    if (target == cur) return {false, cur, 0, "YOU ARE HERE"};
    if (snap.mode == GameMode::TITLE) return {false, cur, 0, "BEGIN A JOURNEY FIRST"};
    if (snap.mode == GameMode::VICTORY || snap.mode == GameMode::GAME_OVER) return {false, cur, 0, "THE JOURNEY HAS ENDED"};
    if (snap.mode != GameMode::TRAVEL) return {false, cur, 0, "FINISH WHAT IS IN FRONT OF YOU FIRST"};
    int next = cur + (target > cur ? 1 : -1);
    return {true, next, abs(r[next].milesFromStart - r[cur].milesFromStart), ""};
}

static void layoutMap() {
    const auto& route = G->route();
    mstops.clear();
    const int r = dotR(), pr = pinR();
    std::vector<Rect> obstacles;
    obstacles.push_back({0, 0, W, HEADER_H + 2});
    if (msel >= 0 && msel < (int)route.size()) {
        int selY = (int)lroundf(masterY(route[msel].mapY) * mz / 4.0f) - moy;
        sheetY = selY > H / 2 ? HEADER_H : H - SHEET_H;
        obstacles.push_back({0, sheetY, W, SHEET_H});
    } else obstacles.push_back({W - 88, H - 46, 88, 46});         // zoom buttons
    for (size_t i = 0; i < route.size(); ++i) {
        MapStop s;
        s.x = (int)lroundf(masterX(route[i].mapX) * mz / 4.0f) - mox;
        s.y = (int)lroundf(masterY(route[i].mapY) * mz / 4.0f) - moy;
        s.onScreen = s.x > -40 && s.x < W + 40 && s.y > -40 && s.y < H + 40;
        s.label = false;
        mstops.push_back(s);
        obstacles.push_back({s.x - r - 2, s.y - r - 2, 2 * r + 4, 2 * r + 4});
        if (i == G->routeIndex()) obstacles.push_back({s.x - pr - 2, s.y - r - 3 * pr - 4, 2 * pr + 4, 3 * pr + 4});
    }
    strip->loadFont(mapFont());
    const int lh = lineHeight(mapFont());
    std::vector<Rect> placed;
    for (size_t i = 0; i < route.size(); ++i) {
        MapStop& s = mstops[i];
        if (s.x < 0 || s.x >= W || s.y < HEADER_H || s.y >= H) continue;   // label only stops in view
        int tw = strip->textWidth(route[i].name.c_str());
        int g = r + 5;
        const Rect cand[] = {
            {s.x + g, s.y - lh / 2, tw, lh}, {s.x - g - tw, s.y - lh / 2, tw, lh},
            {s.x - tw / 2, s.y + g, tw, lh}, {s.x - tw / 2, s.y - g - lh, tw, lh},
            {s.x + g - 2, s.y + 2, tw, lh}, {s.x - g - tw + 2, s.y + 2, tw, lh},
            {s.x + g - 2, s.y - lh - 2, tw, lh}, {s.x - g - tw + 2, s.y - lh - 2, tw, lh},
        };
        long best = LONG_MAX; int bi = 0;
        for (int c = 0; c < 8; ++c) {
            const Rect& k = cand[c];
            long score = c;
            if (k.x < 2 || k.y < HEADER_H + 2 || k.x + k.w > W - 2 || k.y + k.h > H - 2) score += 1000000;
            for (const Rect& o : obstacles) score += 10L * overlap(k, o);
            for (const Rect& o : placed) score += 20L * overlap(k, o);
            if (score < best) { best = score; bi = c; }
        }
        s.lx = cand[bi].x; s.ly = cand[bi].y; s.lw = tw; s.lh = lh;
        s.label = best < 1000000;
        if (s.label) placed.push_back(cand[bi]);
    }
    strip->unloadFont();
}

static void buildMapHits() {
    mhits.clear();
    mhits.push_back({W - 76, 0, 76, 40, M_CLOSE, 0, false});
    if (msel >= 0) {
        Leg leg = legToward(msel);
        const int by = sheetY + SHEET_H - 44;
        if (leg.ok) mhits.push_back({W - M - 130, by, 130 + M, 44, M_TRAVEL, msel, false});
        mhits.push_back({0, by, 150, 44, M_CANCEL, 0, false});
        mhits.push_back({0, sheetY, W, SHEET_H, A_NONE, 0, false});     // the sheet swallows taps
    } else {
        mhits.push_back({W - 88, H - 46, 44, 46, M_ZOOM_OUT, 0, false});
        mhits.push_back({W - 44, H - 46, 44, 46, M_ZOOM_IN, 0, false});
    }
    for (size_t i = 0; i < mstops.size(); ++i) {
        const MapStop& s = mstops[i];
        if (!s.onScreen) continue;
        mhits.push_back({s.x - 18, s.y - 18, 36, 36, M_STOP, (int)i, false});
        if (s.label) mhits.push_back({s.lx - 4, s.ly - 4, s.lw + 8, s.lh + 8, M_STOP, (int)i, false});
    }
}

static void thickLine(int x0, int y0, int x1, int y1, int t, uint16_t c) {
    bool steep = abs(y1 - y0) > abs(x1 - x0);
    for (int k = 0; k < t; ++k) {
        int o = k - t / 2;
        if (steep) strip->drawLine(x0 + o, y0, x1 + o, y1, c);
        else       strip->drawLine(x0, y0 + o, x1, y1 + o, c);
    }
}

static void haloText(const char* s, int x, int y, uint16_t fg, uint16_t halo) {
    strip->setTextColor(halo);
    for (int dy = -1; dy <= 1; ++dy)
        for (int dx = -1; dx <= 1; ++dx)
            if (dx || dy) strip->drawString(s, x + dx, y + dy);
    strip->setTextColor(fg);
    strip->drawString(s, x, y);
}

static void drawMapOverlayInto(int sy, int rows) {
    const auto& route = G->route();
    const int r = dotR(), t = lineT(), pr = pinR();
    const int cur = (int)G->routeIndex();
    for (size_t i = 1; i < mstops.size(); ++i)
        thickLine(mstops[i - 1].x, mstops[i - 1].y - sy, mstops[i].x, mstops[i].y - sy, t, C_INK);
    for (size_t i = 0; i < mstops.size(); ++i) {
        const MapStop& s = mstops[i];
        strip->fillCircle(s.x, s.y - sy, r + 1, C_PAPER);
        strip->fillCircle(s.x, s.y - sy, r, C_INK);
        if ((int)i == msel) { strip->drawCircle(s.x, s.y - sy, r + 5, C_INK); strip->drawCircle(s.x, s.y - sy, r + 6, C_INK); }
    }
    // The household's marker: a pin standing on the current stop.
    if (cur < (int)mstops.size()) {
        const MapStop& s = mstops[cur];
        int cy = s.y - sy - r - 2 * pr;
        strip->fillTriangle(s.x - pr + 1, cy + 2, s.x + pr - 1, cy + 2, s.x, s.y - sy - r + 1, C_PAPER);
        strip->fillCircle(s.x, cy, pr + 1, C_PAPER);
        strip->fillTriangle(s.x - pr + 2, cy + 2, s.x + pr - 2, cy + 2, s.x, s.y - sy - r, C_PIN);
        strip->fillCircle(s.x, cy, pr, C_PIN);
        strip->fillCircle(s.x, cy, max(2, pr / 3), C_PAPER);
    }
    strip->loadFont(mapFont());
    strip->setCallback(stripColorAt);
    strip->setTextDatum(TL_DATUM);
    for (size_t i = 0; i < mstops.size(); ++i) {
        const MapStop& s = mstops[i];
        if (!s.label || s.ly + s.lh + 2 <= sy || s.ly - 2 >= sy + rows) continue;
        haloText(route[i].name.c_str(), s.lx, s.ly - sy, C_INK, C_PAPER);
    }
    strip->unloadFont();

    // Header bar.
    if (sy < HEADER_H) {
        stripBlend(0, 0, W, HEADER_H, sy, rows, C_BLACK, 255);
        strip->loadFont(FONT_LABEL);
        strip->setCallback(stripColorAt);
        strip->setTextColor(C_WHITE);
        strip->setTextDatum(ML_DATUM);
        strip->drawString("JOURNEY MAP", M - 10, HEADER_H / 2 - sy);
        const Location* l = currentStop();
        String sub = "DAY " + String(snap.day) + "  \xC2\xB7  " + String(l ? l->milesFromStart : 0) + " OF " +
                     String(totalMiles()) + " MI";
        strip->setTextColor(C_DIM);
        strip->drawString(sub, 112, HEADER_H / 2 - sy);
        strip->setTextColor(C_WHITE);
        strip->setTextDatum(MR_DATUM);
        strip->drawString("CLOSE", W - M + 8, HEADER_H / 2 - sy);
        strip->unloadFont();
    }

    if (msel < 0) {
        // Zoom buttons, bottom right; a hint, bottom left.
        if (sy + rows > H - 46) {
            for (int b = 0; b < 2; ++b) {
                int bx = W - 84 + b * 42, by = H - 42;
                bool enabled = b == 0 ? mz > 1 : mz < 4;
                stripBlend(bx, by, 36, 36, sy, rows, C_BLACK, 190);
                uint16_t c = enabled ? C_WHITE : 0x6B4D;
                strip->fillRect(bx + 11, by + 17 - sy, 14, 2, c);
                if (b == 1) strip->fillRect(bx + 17, by + 11 - sy, 2, 14, c);
            }
            strip->loadFont(FONT_LABEL);
            strip->setCallback(stripColorAt);
            const char* hint = snap.mode == GameMode::TRAVEL ? "TAP A PLACE TO TRAVEL" : "TAP A PLACE";
            int tw = strip->textWidth(hint);
            stripBlend(8, H - 34, tw + 16, 22, sy, rows, C_BLACK, 170);
            strip->setTextColor(C_WHITE);
            strip->setTextDatum(ML_DATUM);
            strip->drawString(hint, 16, H - 23 - sy);
            strip->unloadFont();
        }
        return;
    }

    // The sheet for the selected stop.
    if (sy + rows <= sheetY || sy >= sheetY + SHEET_H) return;
    const int sb = sheetY + SHEET_H;      // sheet bottom
    stripBlend(0, sheetY, W, SHEET_H, sy, rows, C_BLACK, 225);
    stripBlend(M, sb - 45, W - 2 * M, 1, sy, rows, C_WHITE, A_RULE);
    Leg leg = legToward(msel);
    const Location& dest = route[msel];
    String status;
    if (!leg.ok) status = leg.why;
    else if (leg.next == msel)
        status = String(leg.miles) + " MILES  \xC2\xB7  ABOUT " + travelDays(leg.miles) + (travelDays(leg.miles) == 1 ? " DAY" : " DAYS");
    else
        status = "FIRST TO " + upper(route[leg.next].name) + ", " + leg.miles + " MI  \xC2\xB7  " +
                 travelDays(leg.miles) + (travelDays(leg.miles) == 1 ? " DAY" : " DAYS");
    strip->loadFont(FONT_QUOTE);
    strip->setCallback(stripColorAt);
    strip->setTextColor(C_WHITE);
    strip->setTextDatum(TL_DATUM);
    strip->drawString(dest.name.c_str(), M, sheetY + 8 - sy);
    strip->unloadFont();
    strip->loadFont(FONT_LABEL);
    strip->setCallback(stripColorAt);
    strip->setTextColor(leg.ok ? C_DIM : C_TEXT);
    strip->setTextDatum(TL_DATUM);
    strip->drawString(status, M, sheetY + 33 - sy);
    strip->setTextDatum(ML_DATUM);
    strip->setTextColor(C_WHITE);
    strip->drawString(leg.ok ? "CANCEL" : "BACK", M, sb - 22 - sy);
    if (leg.ok) {
        const char* label = leg.next == msel ? "TRAVEL HERE" : "HEAD THIS WAY";
        int bw = strip->textWidth(label) + 36, bx = W - M - bw;
        stripBlend(bx, sb - 40, bw, 34, sy, rows, C_WHITE, 255);
        strip->setTextColor(C_BLACK);
        strip->setTextDatum(MC_DATUM);
        strip->drawString(label, bx + bw / 2 + 1, sb - 23 - sy);
    }
    strip->unloadFont();
}

// The year of the game's date ("Sep 16, 1836"), or 1864 if it has none.
static int mapYear() {
    const std::string& d = snap.dateLabel;
    for (size_t i = d.size(); i >= 4; --i)
        if (isdigit((unsigned char)d[i - 1]) && isdigit((unsigned char)d[i - 2]) && isdigit((unsigned char)d[i - 3]) &&
            isdigit((unsigned char)d[i - 4]))
            return atoi(d.substr(i - 4, 4).c_str());
    return 1864;
}

static void renderMap() {
    uint32_t t0 = millis();
    clampMap();
    layoutMap();
    buildMapHits();
    // The roads, the bridge and "Overland Road" are on the map from 1862, when the
    // stage road came through; before that the valley has none.
    const String stem = mz == 1 ? "/v2/scenes/20-trail-map" : mz == 2 ? "/v2/map/z2" : "/v2/map/z4";
    String path = stem + ".raw";
    if (mapYear() >= 1862 && SD.exists(stem + "+roads-1862.raw")) path = stem + "+roads-1862.raw";
    const int mw = W * mz;
    File f = SD.open(path);
    if (!f || f.size() != (uint32_t)mw * H * mz * 2) {
        if (f) f.close();
        Serial.printf("[V2] map level missing: %s\n", path.c_str());
        if (mz > 1) { mz = 1; mox = moy = 0; renderMap(); return; }
        T->fillScreen(C_BLACK);
        T->setTextFont(1); T->setTextColor(C_WHITE, C_BLACK);
        T->drawString("Map missing on SD card - tap to return", 18, 110, 1);
        mhits.clear();
        mhits.push_back({0, 0, W, H, M_CLOSE, 0, false});
        return;
    }
    uint16_t* img = (uint16_t*)strip->getPointer();
    for (int sy = 0; sy < H; sy += STRIP) {
        const int rows = min(STRIP, H - sy);
        bool ok = true;
        if (mz == 1) ok = f.seek((uint32_t)sy * W * 2) && f.read((uint8_t*)img, rows * W * 2) == rows * W * 2;
        else
            for (int r = 0; r < rows && ok; ++r)
                ok = f.seek(((uint32_t)(moy + sy + r) * mw + mox) * 2) &&
                     f.read((uint8_t*)&img[r * W], W * 2) == W * 2;
        if (!ok) memset(img, 0x10, rows * W * 2);
        for (int i = 0; i < rows * W; ++i) img[i] = __builtin_bswap16(img[i]);   // sprite order
        drawMapOverlayInto(sy, rows);
        if (shotOn) Serial.write((const uint8_t*)img, rows * W * 2);
        T->setSwapBytes(false);
        T->pushImage(0, sy, W, rows, img);
        T->setSwapBytes(true);
    }
    f.close();
    Serial.printf("[V2] map x%d at %d,%d, selected %d, drawn in %u ms\n", mz, mox, moy, msel,
                  (unsigned)(millis() - t0));
}

static void openMap() {
    mapVisible = true;
    msel = -1;
    renderMap();
}

static void closeMap() {
    mapVisible = false;
    msel = -1;
    lastTopKey = "";
    show(screen);
}

static void zoomMap(int dir) {
    int nz = dir > 0 ? min(4, mz * 2) : max(1, mz / 2);
    if (nz == mz) return;
    float cx, cy;                       // keep this master point at the centre of the screen
    if (mz == 1 && nz > 1 && G->routeIndex() < G->route().size()) {
        const Location& l = G->route()[G->routeIndex()];
        cx = masterX(l.mapX); cy = masterY(l.mapY);          // first zoom: on the household
    } else {
        cx = (mox + W / 2) * 4.0f / mz; cy = (moy + H / 2) * 4.0f / mz;
    }
    mz = nz;
    mox = (int)(cx * mz / 4.0f) - W / 2;
    moy = (int)(cy * mz / 4.0f) - H / 2;
    renderMap();
}

static int mapHitAt(int x, int y) {
    for (size_t i = 0; i < mhits.size(); ++i) {
        const Hit& h = mhits[i];
        if (x >= h.x && x < h.x + h.w && y >= h.y && y < h.y + h.h) return (int)i;
    }
    return -1;
}

static void mapTap(int x, int y) {
    int i = mapHitAt(x, y);
    Action a = i >= 0 ? mhits[i].act : A_NONE;
    Serial.printf("[V2] map tap %d,%d -> %s\n", x, y, actionName(a));
    switch (a) {
    case M_CLOSE:    closeMap(); break;
    case M_ZOOM_IN:  zoomMap(+1); break;
    case M_ZOOM_OUT: zoomMap(-1); break;
    case M_STOP:     msel = mhits[i].idx; renderMap(); break;
    case M_CANCEL:   msel = -1; renderMap(); break;
    case M_TRAVEL: {
        Leg leg = legToward(mhits[i].idx);
        if (!leg.ok) break;
        Serial.printf("[V2] travel toward %s via %s\n", G->route()[mhits[i].idx].name.c_str(),
                      G->route()[leg.next].name.c_str());
        G->travelTo(G->route()[leg.next].id);
        mapVisible = false; msel = -1;
        refreshSnapshot();
        lastTopKey = "";
        enterMode(true);
        break;
    }
    case A_NONE:
        if (msel >= 0 && (i < 0)) { msel = -1; renderMap(); }
        break;
    default: break;
    }
}

// --- Actions -----------------------------------------------------------------
// Start chapter i, beginning with the flags carried from the one before (or none).
static void beginChapter(int i, const std::set<std::string>& carry) {
    if (i < 0 || !loadChapterWorld(CHAPTERS[i].id)) {
        note = "That chapter is not on the SD card.";
        show(S_CHOICE);
        return;
    }
    G->setCarriedFlags(carry);
    G->seed(esp_random());
    G->startGame();
    refreshSnapshot();
    lastTopKey = "";
    enterMode(true);
}

static void choose(int code) {
    if (code <= O_CHAPTER && code > O_CHAPTER - N_CHAPTERS) { beginChapter(O_CHAPTER - code, {}); return; }
    switch (code) {
    case O_NEXT_CHAPTER: {
        std::set<std::string> carry = G->flags();     // what this chapter's player did goes forward
        beginChapter(nextChapter(), carry);
        break;
    }
    case O_START:
        G->seed(esp_random());
        G->startGame();
        refreshSnapshot();
        lastTopKey = "";
        enterMode(true);
        break;
    case O_TITLE:
        loadChapterWorld("1864");
        G->setCarriedFlags({});
        refreshSnapshot();
        show(S_SCENE);
        break;
    case O_LOAD:
        if (loadGame()) { refreshSnapshot(); note = "Journey loaded."; enterMode(true); }
        else { note = "There is no saved journey on the SD card."; show(S_CHOICE); }
        break;
    case O_TRAVEL:
        G->travel();
        refreshSnapshot();
        enterMode(true);
        break;
    case O_TRADE:  G->openTrade(); refreshSnapshot(); enterMode(false); break;
    case O_CAMP:   G->openCamp();  refreshSnapshot(); enterMode(false); break;
    case O_SAVE:
        note = saveGame() ? "Journey saved to the SD card." : "Could not save to the SD card.";
        show(S_CHOICE);
        break;
    case O_MORE: ++optPage; show(S_CHOICE); break;
    default:          // an event choice, a trade, a camp action, or Continue
        G->chooseOption(code);
        refreshSnapshot();
        enterMode(false);
        break;
    }
}

static void perform(const Hit& h) {
    switch (h.act) {
    case A_MAP:       openMap(); break;
    case A_HOUSEHOLD: beforeHousehold = screen; show(S_HOUSEHOLD); break;
    case A_CLOSE_HOUSEHOLD: show(beforeHousehold); break;
    case A_READ:      show(S_READ); break;
    case A_SCENE:     show(S_SCENE); break;
    case A_BACK_READ: show(S_READ); break;
    case A_MORE:      ++page; show(screen); break;
    case A_DECIDE: {
        auto o = options();
        if (o.empty()) show(S_SCENE);
        else if (snap.mode == GameMode::RESULT) choose(0);
        else show(S_CHOICE);
        break;
    }
    case A_CHOOSE:
        if (h.idx < (int)shownOpts.size()) {
            Serial.printf("[V2] choose %d: %s\n", h.idx, shownOpts[h.idx].label.c_str());
            choose(shownOpts[h.idx].code);
        }
        break;
    case A_CONTINUE: choose(0); break;
    default: break;
    }
}

// --- Art view ----------------------------------------------------------------
// The painting alone. At 1x it is the scene file with its loops and snow; zoomed, a
// 320x240 window of the 2x or 4x copy. Without a copy on the card, the 1x painting
// is enlarged instead.
static File zoomFile;
static bool viewHint = false;            // the gesture hint, shown the first time after power-on
static bool viewHintShown = false;

// The zoom copies are stored in vertical stripes (import_art.py), so the rows of a
// strip under one stripe are a single read.
static constexpr int ZOOM_STRIPE = 160;
static uint16_t stripeBuf[STRIP * ZOOM_STRIPE];

static bool readZoomRows(uint16_t* img, int sy, int rows) {
    const int zw = W * vz, zh = H * vz;
    if (zoomFile && zoomFile.size() == (uint32_t)zw * zh * 2) {
        for (int s = vox / ZOOM_STRIPE; s * ZOOM_STRIPE < vox + W; ++s) {
            const uint32_t at = ((uint32_t)s * zh + voy + sy) * ZOOM_STRIPE * 2;
            const int bytes = rows * ZOOM_STRIPE * 2;
            if (!zoomFile.seek(at) || zoomFile.read((uint8_t*)stripeBuf, bytes) != bytes) return false;
            const int x0 = max(vox, s * ZOOM_STRIPE), x1 = min(vox + W, (s + 1) * ZOOM_STRIPE);
            for (int r = 0; r < rows; ++r)
                memcpy(&img[r * W + x0 - vox], &stripeBuf[r * ZOOM_STRIPE + x0 - s * ZOOM_STRIPE], (x1 - x0) * 2);
        }
        return true;
    }
    if (!bgFile) return false;
    uint16_t src[W / 2 + 2];
    const int sx = vox / vz, n = min(W - sx, W / vz + 1);
    for (int r = 0; r < rows; ++r) {
        if (!bgFile.seek(((uint32_t)((voy + sy + r) / vz) * W + sx) * 2) ||
            bgFile.read((uint8_t*)src, n * 2) != n * 2) return false;
        for (int x = 0; x < W; ++x) img[r * W + x] = src[min(n - 1, (vox + x) / vz - sx)];
    }
    return true;
}

static void openZoom() {
    if (zoomFile) zoomFile.close();
    zoomFile = File();
    if (vz == 1) return;
    String name = scenePath.substring(scenePath.lastIndexOf('/') + 1);
    String path = "/v2/zoom/z" + String(vz) + "/" + name;
    if (SD.exists(path)) zoomFile = SD.open(path);
    if (!zoomFile) Serial.printf("[V2] no zoom copy for %s at %dx: enlarging\n", name.c_str(), vz);
}

static void viewOps() {
    ops.clear(); hits.clear(); pressedHit = -1;
    scrim = Scrim{};
    if (!viewHint) return;
    scrim.top = 176; scrim.ramp = 212; scrim.a1 = 0.45f; scrim.a2 = 0.7f;
    opText(FONT_LABEL, "TAP TO ZOOM", M, H - 20, C_TEXT, ML_DATUM);
    opText(FONT_LABEL, "HOLD TO RETURN", W - M, H - 20, C_TEXT, MR_DATUM);
}

static void renderView() {
    uint32_t t0 = millis();
    vox = constrain(vox, 0, W * vz - W);
    voy = constrain(voy, 0, H * vz - H);
    snowShown = vz == 1;
    renderRows(0, H);
    Serial.printf("[V2] view x%d at %d,%d in %u ms\n", vz, vox, voy, (unsigned)(millis() - t0));
}

static bool enterView() {
    if (viewOn || splashOn || mapVisible || screen == S_HOUSEHOLD || !bgFile) return false;
    viewOn = true;
    vz = 1; vox = voy = 0;
    textTop = H;                         // the loops and snow use the whole painting
    viewHint = !viewHintShown;
    viewHintShown = true;
    viewOps();
    renderView();
    return true;
}

static void exitView() {
    viewOn = false;
    vz = 1;
    if (zoomFile) zoomFile.close();
    zoomFile = File();
    lastTopKey = "";
    show(screen);
}

// Zoom one step in around a point on the screen, which moves to the centre; from 4x
// back out to the whole painting.
static void zoomViewAt(int x, int y) {
    const int nz = vz == 4 ? 1 : vz * 2;
    vox = (vox + x) * nz / vz - W / 2;
    voy = (voy + y) * nz / vz - H / 2;
    vz = nz;
    openZoom();
    renderView();
}

static void dropViewHint() {
    if (!viewHint) return;
    viewHint = false;
    viewOps();
    if (vz == 1) renderRows(170, H);     // zoomed, the next render clears it
}

// --- Touch -------------------------------------------------------------------
static bool touchXY(int& x, int& y) {
    int rx, ry;
    if (!cyd::touchRead(rx, ry)) return false;
    x = cyd::TOUCH_FLIP_X ? map(rx, cyd::TOUCH_MIN_X, cyd::TOUCH_MAX_X, W, 0) : map(rx, cyd::TOUCH_MIN_X, cyd::TOUCH_MAX_X, 0, W);
    y = cyd::TOUCH_FLIP_Y ? map(ry, cyd::TOUCH_MIN_Y, cyd::TOUCH_MAX_Y, H, 0) : map(ry, cyd::TOUCH_MIN_Y, cyd::TOUCH_MAX_Y, 0, H);
    x = constrain(x, 0, W - 1); y = constrain(y, 0, H - 1);
    return true;
}

static int hitAt(int x, int y) {
    // Pressable targets first, so a button wins over a full-screen "tap anywhere" area.
    for (int pass = 0; pass < 2; ++pass)
        for (size_t i = 0; i < hits.size(); ++i) {
            const Hit& h = hits[i];
            if (h.pressable != (pass == 0)) continue;
            if (x >= h.x && x < h.x + h.w && y >= h.y && y < h.y + h.h) return (int)i;
        }
    return -1;
}

static int downHit = -1;
static int downX = 0, downY = 0, lastX = 0, lastY = 0;
static uint32_t downT = 0;
static bool holdFired = false;           // this touch was a hold: its release does nothing
static bool panned = false;              // this touch moved the art view
static int panX0 = 0, panY0 = 0;
static constexpr uint32_t HOLD_MS = 600;
static constexpr int SLOP = 10;          // a finger moving less than this is still a tap or a hold

static void leaveSplash();
static bool splashTapReady();

static void onPress(int x, int y) {
    downX = lastX = x; downY = lastY = y;
    downT = millis(); holdFired = false; panned = false;
    if (splashOn) { downHit = -1; return; }
    if (viewOn) { downHit = -1; panX0 = vox; panY0 = voy; dropViewHint(); return; }
    if (mapVisible) { downHit = -1; Serial.printf("[V2] touch %d,%d on map\n", x, y); return; }
    downHit = hitAt(x, y);
    Serial.printf("[V2] touch %d,%d -> %s\n", x, y, downHit >= 0 ? actionName(hits[downHit].act) : "none");
    if (downHit >= 0 && hits[downHit].pressable) setPressed(downHit);
}

static void onMove(int x, int y) {
    lastX = x; lastY = y;
    if (!viewOn || vz == 1 || holdFired) return;
    int dx = x - downX, dy = y - downY;
    if (!panned && dx * dx + dy * dy < SLOP * SLOP) return;
    panned = true;                       // the painting follows the finger
    int nx = constrain(panX0 - dx, 0, W * vz - W), ny = constrain(panY0 - dy, 0, H * vz - H);
    if (abs(nx - vox) + abs(ny - voy) < 3) return;
    vox = nx; voy = ny;
    renderView();
}

// A finger held still: the art view comes and goes. True if it did something.
static bool onHold() {
    if (viewOn) { exitView(); return true; }
    if (!enterView()) return false;
    downHit = -1;
    return true;
}

static void onRelease() {
    if (holdFired) { holdFired = false; return; }
    if (viewOn) { if (!panned) zoomViewAt(downX, downY); return; }
    if (splashOn) { if (splashTapReady()) leaveSplash(); return; }
    if (mapVisible) {
        int dx = lastX - downX, dy = lastY - downY;
        if (mz > 1 && dx * dx + dy * dy > 12 * 12) {     // a drag pans the map
            mox -= dx; moy -= dy;
            renderMap();
        } else {
            mapTap(downX, downY);
        }
        return;
    }
    if (downHit >= 0) { Hit h = hits[downHit]; downHit = -1; perform(h); }
}

// --- Serial commands ---------------------------------------------------------
static String cmdBuf;

static void printState() {
    Serial.printf("[V2] state: mode=%s screen=%s scene=%s map=%d x%d %d,%d stop=%s day=%d\n", modeName(snap.mode),
                  screenName(screen), sceneSlug.c_str(), mapVisible, mz, mox, moy, snap.locationName.c_str(), snap.day);
    if (viewOn) Serial.printf("[V2] view x%d at %d,%d%s\n", vz, vox, voy, zoomFile ? "" : (vz > 1 ? " (enlarged)" : ""));
    Serial.printf("[V2] chapter=%s date=%s headline: %s\n", G->chapter().id.c_str(), snap.dateLabel.c_str(),
                  snap.headline.c_str());
    const auto& hs = mapVisible ? mhits : hits;
    for (const Hit& h : hs)
        Serial.printf("[V2]   hit %s idx %d at %d,%d %dx%d\n", actionName(h.act), h.idx, h.x, h.y, h.w, h.h);
    if (!mapVisible && screen == S_CHOICE)
        for (size_t i = 0; i < shownOpts.size(); ++i) Serial.printf("[V2]   option %u: %s\n", (unsigned)i, shownOpts[i].label.c_str());
}

static void showSplashForTest(int state);

static void handleCommand(String c) {
    c.trim();
    int a, b, d, e;
    if (c.startsWith("t ") && sscanf(c.c_str() + 2, "%d %d", &a, &b) == 2) { onPress(a, b); onRelease(); }
    else if (c.startsWith("d ") && sscanf(c.c_str() + 2, "%d %d %d %d", &a, &b, &d, &e) == 4) {
        onPress(a, b); onMove(d, e); onRelease();
    } else if (c.startsWith("hold ") && sscanf(c.c_str() + 5, "%d %d", &a, &b) == 2) {
        onPress(a, b); holdFired = onHold(); onRelease();
    } else if (c.startsWith("baud ")) {         // baud N: until the next reset
        long n = c.substring(5).toInt();
        Serial.printf("BAUD %ld\n", n);
        Serial.flush();
        delay(20);
        Serial.updateBaudRate(n);
    } else if (c == "shot") {
        Serial.printf("SHOT %u\n", (unsigned)(W * H * 2));
        shotOn = true;
        if (mapVisible) renderMap(); else if (viewOn) renderRows(0, H); else { lastTopKey = ""; renderRows(0, H); }
        shotOn = false;
        Serial.println("\nEND");
    } else if (c == "state") printState();
    else if (c.startsWith("splash ")) showSplashForTest(c.substring(7).toInt());   // 0-4: checking .. lost
    else if (c.startsWith("snow ")) {           // snow on | off | auto (auto: brief 24 only)
        String v = c.substring(5);
        snowForce = v == "on" ? 1 : v == "off" ? 0 : -1;
        if (setSnow(snowForce >= 0 ? snowForce == 1 : snowWanted) && !mapVisible && !splashOn) {
            lastTopKey = "";
            renderRows(0, H);
        }
        Serial.printf("[V2] snow %s, heap=%u\n", snowFin ? "falling" : "off", (unsigned)ESP.getFreeHeap());
    }
    else if (c.startsWith("ls ")) {             // ls DIR: "LS D name" or "LS F name size" per entry, then "LS END"
        File d = SD.open(c.substring(3));
        if (d && d.isDirectory())
            for (File e = d.openNextFile(); e; e = d.openNextFile()) {
                if (e.isDirectory()) Serial.printf("LS D %s\n", e.name());
                else Serial.printf("LS F %s %u\n", e.name(), (unsigned)e.size());
                e.close();
            }
        if (d) d.close();
        Serial.println("LS END");
    }
    else if (c.startsWith("md5 ")) {            // md5 PATH: "MD5 hex size PATH", to check the card against the repo
        String path = c.substring(4);
        File f = SD.open(path);
        if (!f || f.isDirectory()) { Serial.printf("MD5 FAIL 0 %s\n", path.c_str()); if (f) f.close(); return; }
        MD5Builder md5;
        md5.begin();
        md5.addStream(f, f.size());
        md5.calculate();
        Serial.printf("MD5 %s %u %s\n", md5.toString().c_str(), (unsigned)f.size(), path.c_str());
        f.close();
    }
    else if (c.startsWith("mv ")) {             // mv FROM TO: rename a file on the card
        int sp = c.indexOf(' ', 3);
        String from = c.substring(3, sp), to = c.substring(sp + 1);
        Serial.printf("MV %s %s\n", sp > 0 && SD.rename(from, to) ? "OK" : "FAIL", to.c_str());
    }
    else if (c.startsWith("rm ")) {             // rm PATH: delete a file on the card (test files)
        String path = c.substring(3);
        Serial.printf("RM %s %s\n", SD.remove(path) ? "OK" : "FAIL", path.c_str());
    }
    else if (c.startsWith("put ")) {
        // put PATH SIZE, then exactly SIZE raw bytes: write a file to the card
        // (content updates without taking the card out). Replies "PUT OK n" or "PUT FAIL".
        int sp = c.lastIndexOf(' ');
        String path = c.substring(4, sp);
        long size = c.substring(sp + 1).toInt();
        for (int i = 1; i < (int)path.length(); ++i)
            if (path[i] == '/') SD.mkdir(path.substring(0, i));
        File f = SD.open(path, FILE_WRITE);
        Serial.println(f ? "PUT READY" : "PUT FAIL");
        if (!f) return;
        long got = 0;
        uint8_t buf[256];
        uint32_t t0 = millis();
        while (got < size && millis() - t0 < 20000) {
            int n = Serial.readBytes(buf, (size_t)min((long)sizeof buf, size - got));
            if (n <= 0) continue;
            f.write(buf, n); t0 = millis();
            if ((got + n) / 4096 != got / 4096) Serial.printf("ACK %ld\n", got + n);   // send the next 4 KB
            got += n;
        }
        f.close();
        Serial.printf("PUT %s %ld %s\n", got == size ? "OK" : "FAIL", got, path.c_str());
    }
}

// --- SD card splash ----------------------------------------------------------
// Shown at power-on while the card is checked, and whenever the card is taken
// out. Painted by code (dusk sky, two ridges, the river, stars) so it works with
// no card at all. The artist's splash painting (brief 65) will replace it.
enum CardState { CARD_CHECKING, CARD_NONE, CARD_MISSING, CARD_READY, CARD_LOST };
static CardState cardState = CARD_CHECKING;
static String cardDetail;
static bool resumeAfterSplash = false;     // the card came out mid-game: carry on when it is back
static bool bootSplash = true;             // at power-on a ready card goes on to the title by itself
static bool splashHold = false;            // "splash N" test screens stay until tapped
static uint32_t sdHz = 20000000;
// The painted splash (brief 65) is built into the firmware, so it shows with no
// card: include/v2_splash.h, made by tools/v2/make_splash.py.
static void splashRow(uint16_t* row, int y) {
    memcpy(row, &V2_SPLASH565[y * W], W * 2);
}

static const char* cardLabel() {
    switch (cardState) {
    case CARD_CHECKING: return "CHECKING THE SD CARD";
    case CARD_NONE:     return "NO SD CARD";
    case CARD_MISSING:  return "SD CARD: FILES MISSING";
    case CARD_READY:    return "SD CARD READY";
    case CARD_LOST:     return "THE SD CARD WAS REMOVED";
    }
    return "";
}

static void buildSplash() {
    ops.clear(); hits.clear(); pressedHit = -1;
    scrim = Scrim{};
    textTop = 160;                                // the stars and smoke move above the status panel
    // The wordmark and the subtitle ("The Cache la Poudre, 1836 to today") are in the painting.
    // Status panel: a card icon, the state, and what to do.
    const int py = 168;
    opFill(0, py - 8, W, H - py + 8, C_BLACK, 215);
    opFill(M, py - 8, W - 2 * M, 1, C_WHITE, A_RULE);
    uint16_t ic = cardState == CARD_READY ? C_WHITE : cardState == CARD_CHECKING ? C_DIM : C_WARN;
    int ix = M, iy = py + 4;                      // a microSD card outline, 16 x 22
    opFill(ix, iy, 12, 1, ic, 255); opFill(ix + 12, iy, 1, 4, ic, 255); opFill(ix + 12, iy + 4, 4, 1, ic, 255);
    opFill(ix + 16, iy + 4, 1, 18, ic, 255); opFill(ix, iy + 22, 17, 1, ic, 255); opFill(ix, iy, 1, 22, ic, 255);
    for (int k = 0; k < 4; ++k) opFill(ix + 3 + k * 3, iy + 3, 1, 4, ic, 255);
    opText(FONT_LABEL, cardLabel(), M + 28, py + 6, ic);
    String what;
    switch (cardState) {
    case CARD_CHECKING: what = "One moment."; break;
    case CARD_NONE:     what = "Insert the game's microSD card."; break;
    case CARD_MISSING:  what = "Copy data/ to the card. " + cardDetail; break;
    case CARD_READY:    what = resumeAfterSplash ? "Tap to carry on where you left off." : "Tap to begin."; break;
    case CARD_LOST:     what = "Put it back to carry on where you left off."; break;
    }
    auto l = wrap(FONT_BODY, what, W - 2 * M - 28);
    for (size_t i = 0; i < l.size() && i < 2; ++i) opText(FONT_BODY, l[i], M + 28, py + 22 + i * LH_BODY, C_TEXT);
    if (cardState == CARD_READY) hits.push_back({0, 0, W, H, A_NONE, 1, false});
}

static void renderSplash() {
    splashOn = true;
    loopsOn = false;
    buildSplash();
    renderRows(0, H);
    Serial.printf("[V2] splash: %s %s\n", cardLabel(), cardDetail.c_str());
}

// Re-mount the card and look for what the game needs.
static CardState checkCard() {
    if (bgFile) bgFile.close();
    bgFile = File();
    sceneSlug = ""; sceneBase = ""; scenePath = "";
    SD.end();
    if (!cyd::sdBegin(sdHz) && !cyd::sdBegin(sdHz = 4000000)) return CARD_NONE;
    const char* need[] = {"/v2/scenes/01-cover.raw", "/v2/scenes/02-laporte.raw", "/v2/bird.spr"};
    cardDetail = "";
    for (const char* n : need)
        if (!SD.exists(n)) { cardDetail = String("Missing ") + n; return CARD_MISSING; }
    if (birdSpr.frames == 0) loadSprite("/v2/bird.spr", birdSpr);
    return CARD_READY;
}

// Cheap test during play: can the cover painting still be read?
static bool cardStillThere() {
    File f = SD.open("/v2/scenes/01-cover.raw");
    uint8_t b[2];
    bool ok = f && f.read(b, 2) == 2;
    if (f) f.close();
    return ok;
}

static void enterSplash(CardState st) {
    if (viewOn) { viewOn = false; vz = 1; zoomFile = File(); }   // the card is gone: back to the text after
    cardState = st;
    renderSplash();
}

static bool splashTapReady() { return cardState == CARD_READY || splashHold; }

static void leaveSplash() {
    bootSplash = false;
    splashHold = false;
    splashOn = false;
    cardLost = false;
    lastTopKey = "";
    sceneSlug = ""; sceneBase = ""; scenePath = "";
    if (resumeAfterSplash) {
        resumeAfterSplash = false;
        if (mapVisible) renderMap(); else show(screen);
    } else {
        refreshSnapshot();
        show(S_SCENE);
    }
}

static void showSplashForTest(int state) {
    resumeAfterSplash = true;
    splashHold = true;
    enterSplash((CardState)constrain(state, 0, 4));
}

// --- Main loop ---------------------------------------------------------------
void run(TFT_eSPI& tft, GameEngine& game) {
    T = &tft; G = &game;
    Serial.println("[V2] Poudre Trail v2");

    for (Patch* p : patches) {
        p->px = (uint16_t*)malloc(p->w * p->h * 2);
        p->fin = (uint16_t*)malloc(p->w * p->h * 2);
    }
    strip = new TFT_eSprite(&tft);
    strip->setColorDepth(16);
    if (!strip->createSprite(W, STRIP)) {
        Serial.println("[V2] no memory for the strip buffer");
        for (;;) delay(1000);
    }
    tft.setSwapBytes(true);
    initSplashLoops();

    // The splash checks the card; the title follows once it is ready.
    enterSplash(CARD_CHECKING);
    uint32_t splashT = millis();
    enterSplash(checkCard());
    Serial.printf("[V2] SD at %u MHz, heap free=%u maxBlock=%u\n", (unsigned)(sdHz / 1000000),
                  (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getMaxAllocHeap());

    uint32_t frame = 0, statT = millis(), busyUs = 0, frames = 0, cardT = millis();
    bool wasDown = false; int upCount = 0;
    for (;;) {
        uint32_t f0 = micros();

        if (splashOn) {
            // Re-check the card each second until it is ready; leave on a tap, or by
            // itself at power-on and when the card comes back mid-game.
            if (!splashHold && cardState != CARD_READY && millis() - cardT >= 1000) {
                cardT = millis();
                CardState st = checkCard();
                if (st == CARD_READY) {
                    if (resumeAfterSplash) { leaveSplash(); continue; }
                    enterSplash(st);
                    splashT = millis();
                } else if (st != cardState && cardState != CARD_LOST) enterSplash(st);
            }
            if (cardState == CARD_READY && bootSplash && millis() - splashT > 1500) {
                bootSplash = false;
                leaveSplash();
                continue;
            }
        } else if (cardLost || millis() - cardT >= 3000) {
            cardT = millis();
            if (cardLost || !cardStillThere()) {      // the card is gone: back to the splash
                Serial.println("[V2] SD card removed");
                resumeAfterSplash = snap.mode != GameMode::TITLE;
                cardLost = false;
                enterSplash(CARD_LOST);
                continue;
            }
        }

        const bool still = mapVisible || (screen == S_HOUSEHOLD && !viewOn) || (viewOn && vz > 1);
        if (!splashOn && loopsOn && !still) {
            drawBirds(frame);
            drawSmoke(frame);
            drawWindow(frame);
        }
        if (splashOn || (!artLoops.empty() && !still)) drawArtLoops();
        if (!splashOn && snowFin && snowShown && !still) drawSnow();
        busyUs += micros() - f0; ++frames;

        while (Serial.available()) {
            char ch = Serial.read();
            if (ch == '\n' || ch == '\r') { if (cmdBuf.length()) handleCommand(cmdBuf); cmdBuf = ""; }
            else if (cmdBuf.length() < 120) cmdBuf += ch;
        }

        int tx, ty;
        bool down = touchXY(tx, ty);
        if (down) {
            upCount = 0;
            if (!wasDown) { wasDown = true; onPress(tx, ty); }
            else onMove(tx, ty);
        } else if (wasDown && ++upCount >= 2) {     // released
            wasDown = false;
            onRelease();
        }
        if (wasDown && !holdFired && !panned && millis() - downT >= HOLD_MS) {
            int dx = lastX - downX, dy = lastY - downY;
            if (dx * dx + dy * dy < SLOP * SLOP) holdFired = onHold();
        }

        if (millis() - statT >= 30000) {
            Serial.printf("[V2] loops: avg %u us/frame over %u frames, heap=%u\n",
                          (unsigned)(busyUs / max(1u, frames)), (unsigned)frames, (unsigned)ESP.getFreeHeap());
            statT = millis(); busyUs = 0; frames = 0;
        }
        ++frame;
        uint32_t spent = (micros() - f0) / 1000;
        if (spent < 33) delay(33 - spent);
    }
}

}  // namespace v2proto

#endif  // V2_PROTO
