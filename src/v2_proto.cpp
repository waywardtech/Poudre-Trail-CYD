// v2 prototype: one scene (Laporte) in the approved v2 style, driven by the real
// engine. Build: pio run -e v2-proto -t upload. Assets: tools/v2/make_proto_assets.py,
// copied to /v2/ on the SD card. Design: docs/v2-design.md section 3.
//
// Style: cinematic, museum-crisp. The painting runs edge to edge; text sits on it
// over gradient scrims (no panels). Black and white only, hairline rules, square
// buttons, numbered choices. EB Garamond for titles and quotes, Libre Franklin for
// text and spaced-capital labels.
//
// Rendering: there is no RAM for a full-screen buffer, so the screen is rebuilt in
// 24-row strips. Each strip is read from /v2/scenes/02-laporte.raw, darkened by the scrim for
// its rows, has the overlay (text, rules, buttons) drawn into it, then is pushed.
// Smooth-font edges blend against the real strip pixels. Small loops (birds, smoke,
// a flickering window) keep only the background behind them, apply the same scrim,
// and stop at the top of the text.
#ifdef V2_PROTO

#include <Arduino.h>
#include <SD.h>
#include <TFT_eSPI.h>
#include <vector>
#include "cyd_display.h"
#include "poudre_trail_engine.hpp"
#include "v2_fonts.h"
#include "v2_scene.h"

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
static constexpr uint8_t  A_RULE  = 89;       // hairline: white at 35%
static constexpr uint8_t  A_PRESS = 46;       // pressed row: white at 18%

// Line heights per font, device px.
static constexpr int LH_TITLE = 25, LH_QUOTE = 21, LH_BODY = 17, LH_LABEL = 12;

// --- Colour helpers --------------------------------------------------------
static inline uint16_t blend565(uint16_t bg, uint16_t fg, uint8_t a) {
    uint32_t rb = ((fg & 0xF81F) * a + (bg & 0xF81F) * (255 - a)) >> 8;
    uint32_t g  = ((fg & 0x07E0) * a + (bg & 0x07E0) * (255 - a)) >> 8;
    return (uint16_t)((rb & 0xF81F) | (g & 0x07E0));
}

// --- Scrim -----------------------------------------------------------------
// A fixed top scrim for the place/date label, plus a bottom scrim whose top moves
// with the text: 0 at `top`, `a1` at `ramp`, `a2` at the bottom edge.
struct Scrim { int top = H, ramp = H; float a1 = 0, a2 = 0; };
static Scrim scrim;
static constexpr int TOP_SCRIM_H = 55;
static constexpr float TOP_SCRIM_A = 0.55f;

static uint8_t scrimAlpha(int y) {
    float t = y < TOP_SCRIM_H ? TOP_SCRIM_A * (1.0f - (float)y / TOP_SCRIM_H) : 0.0f;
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
enum OpKind : uint8_t { OP_TEXT, OP_FILL, OP_ARROW };
struct Op {
    OpKind kind;
    const uint8_t* font;   // OP_TEXT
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
static void opArrow(int x, int y, int len, uint16_t c) {
    ops.push_back({OP_ARROW, nullptr, "", x, y, len, 0, c, 255, 0, y - 5, y + 6});
}

// Touch targets.
enum Action { A_NONE, A_READ, A_SCENE, A_MORE, A_DECIDE, A_BACK_READ, A_CONTINUE, A_CHOOSE, A_MAP };
struct Hit { int x, y, w, h; Action act; int idx; bool pressable; };
static std::vector<Hit> hits;
static int pressedHit = -1;

// --- Strip renderer --------------------------------------------------------
static TFT_eSprite* strip;
static File bgFile;

struct Patch { int x, y, w, h; uint16_t* px; };
static Patch sky   = {V2_SKY_X, V2_SKY_Y, V2_SKY_W, V2_SKY_H, nullptr};
static Patch smoke = {V2_SMOKE_X, V2_SMOKE_Y, V2_SMOKE_W, V2_SMOKE_H, nullptr};
static Patch win   = {V2_WINDOW_X, V2_WINDOW_Y, V2_WINDOW_W, V2_WINDOW_H, nullptr};
static Patch* patches[] = {&sky, &smoke, &win};

static uint16_t stripColorAt(uint16_t x, uint16_t y) { return strip->readPixel(x, y); }

static void drawOpsInto(int sy, int rows) {
    const uint8_t* loaded = nullptr;
    for (const Op& o : ops) {
        if (o.y1 <= sy || o.y0 >= sy + rows) continue;
        switch (o.kind) {
        case OP_FILL: {
            int y0 = max(o.y, sy), y1 = min(o.y + o.h, sy + rows);
            int x0 = max(o.x, 0), x1 = min(o.x + o.w, W);
            uint16_t* img = (uint16_t*)strip->getPointer();
            for (int y = y0; y < y1; ++y)
                for (int x = x0; x < x1; ++x) {
                    uint16_t& p = img[(y - sy) * W + x];
                    uint16_t c = __builtin_bswap16(p);
                    p = __builtin_bswap16(o.alpha == 255 ? o.color : blend565(c, o.color, o.alpha));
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
            if (o.font != loaded) {
                if (loaded) strip->unloadFont();
                strip->loadFont(o.font);
                strip->setCallback(stripColorAt);
                loaded = o.font;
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
static uint32_t renderRows(int y0, int y1) {
    uint32_t t0 = millis();
    y0 = max(0, y0); y1 = min(H, y1);
    uint16_t* img = (uint16_t*)strip->getPointer();
    for (int sy = y0; sy < y1; sy += STRIP) {
        int rows = min(STRIP, y1 - sy);
        bgFile.seek((uint32_t)sy * W * 2);
        bgFile.read((uint8_t*)img, rows * W * 2);               // RGB565 little-endian
        for (Patch* p : patches)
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
        drawOpsInto(sy, rows);
        T->setSwapBytes(false);     // strip is already in panel byte order
        T->pushImage(0, sy, W, rows, img);
        T->setSwapBytes(true);
    }
    return millis() - t0;
}

// --- Loops -----------------------------------------------------------------
static int textTop = H;           // loops stop above the text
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

// Push the compose buffer (w x h at x,y) with the scrim applied, clipped above the text.
static void pushClipped(int x, int y, int w, int h) {
    int vis = min(h, textTop - y);
    if (vis <= 0) return;
    for (int r = 0; r < vis; ++r) darkenRow(&compose[r * w], w, scrimAlpha(y + r));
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
        pushClipped(sky.x + x0, sky.y + y0, cw, ch);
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
    pushClipped(smoke.x, smoke.y, sw, sh);
}

static void drawWindow(uint32_t frame) {
    if (frame % 3) return;
    static float glow = 0.5f;
    glow += (random(-100, 101) / 100.0f) * 0.12f;
    glow = constrain(glow, 0.35f, 0.85f);
    for (int i = 0; i < win.w * win.h; ++i)
        compose[i] = blend565(win.px[i], 0xFE8F, (uint8_t)(glow * 170));
    pushClipped(win.x, win.y, win.w, win.h);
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

// --- Screens ---------------------------------------------------------------
enum Screen { S_SCENE, S_READ, S_CHOICE, S_OUTCOME };
static Screen screen = S_SCENE;
static Snapshot snap;
static int page = 0;
static String lastLabel;

static String upper(const std::string& s) { String r = s.c_str(); r.toUpperCase(); return r; }

// "LAPORTE — MAY 12, 1864", top left, on the top scrim.
static void addPlaceLabel() {
    String place = upper(snap.locationName), date = upper(snap.dateLabel);
    int x = M;
    const int y = 17;
    opText(FONT_LABEL, place, x, y, C_WHITE);
    x += textWidth(FONT_LABEL, place) + 4;
    opText(FONT_LABEL, "\xE2\x80\x94", x, y, C_DIM);
    x += textWidth(FONT_LABEL, "\xE2\x80\x94") + 6;
    opText(FONT_LABEL, date, x, y, C_WHITE);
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

static void buildScreen() {
    ops.clear(); hits.clear(); pressedHit = -1;
    addPlaceLabel();
    // A 40-pixel touch target, separate from the scene's read target.
    opText(FONT_LABEL, "MAP", W - M, 17, C_WHITE, TR_DATUM);
    hits.push_back({W - 52, 0, 52, 40, A_MAP, 0, false});
    const int textW = W - 2 * M;

    if (screen == S_SCENE) {
        scrim.top = scrim.ramp = 145; scrim.a1 = 0.0f; scrim.a2 = 0.85f;
        auto title = wrap(FONT_TITLE, snap.headline.c_str(), textW);
        if (title.size() > 2) title.resize(2);
        int ly = H - 20;
        opFill(M, ly, 20, 1, C_WHITE, 255);
        opText(FONT_LABEL, "TAP TO READ", M + 27, ly, C_TEXT, ML_DATUM);
        int ty = ly - 12 - (int)title.size() * LH_TITLE;
        for (size_t i = 0; i < title.size(); ++i) opText(FONT_TITLE, title[i], M, ty + i * LH_TITLE, C_WHITE);
        textTop = ty - 2;
        hits.push_back({0, 40, W, H - 40, A_READ, 0, false});
        return;
    }

    if (screen == S_READ || screen == S_OUTCOME) {
        bool outcome = screen == S_OUTCOME;
        const uint8_t* bodyFont = outcome ? FONT_QUOTE : FONT_BODY;
        const int lh = outcome ? LH_QUOTE : LH_BODY;
        auto lines = wrap(bodyFont, snap.body.c_str(), textW);
        const int actionTop = H - 10 - ROW_H;
        const int titleH = outcome ? 0 : LH_TITLE + 6;
        const int maxLines = max(1, (actionTop - 8 - titleH - 44) / lh);
        int pages = max(1, ((int)lines.size() + maxLines - 1) / maxLines);
        if (page >= pages) page = 0;
        int first = page * maxLines, n = min(maxLines, (int)lines.size() - first);
        int by = actionTop - 8 - n * lh;
        for (int i = 0; i < n; ++i) opText(bodyFont, lines[first + i], M, by + i * lh, outcome ? C_WHITE : C_TEXT);
        int top = by;
        if (!outcome) {
            top = by - titleH;
            opText(FONT_TITLE, ellipsize(FONT_TITLE, snap.headline.c_str(), textW), M, top, C_WHITE);
        }
        bool more = page + 1 < pages;
        if (outcome) {
            opFill(M, actionTop - 5, W - 2 * M, 1, C_WHITE, A_RULE);
            addPrimaryButton(more ? "MORE" : "CONTINUE", actionTop, more ? A_MORE : A_CONTINUE);
        } else {
            addTextAction(more ? "MORE" : (snap.optionLabels.empty() ? "CONTINUE" : "DECIDE"), actionTop,
                          more ? A_MORE : A_DECIDE);
            hits.push_back({0, 0, W, top, A_SCENE, 0, false});     // tap the painting to go back
        }
        if (pages > 1) {
            String pg = String(page + 1) + " / " + pages;
            opText(FONT_LABEL, pg, M, actionTop + ROW_H / 2, C_DIM, ML_DATUM);
        }
        setReadingScrim(top);
        textTop = top - 2;
        return;
    }

    // S_CHOICE: a numbered list separated by hairlines.
    const int n = min((int)snap.optionLabels.size(), 4);
    const int rowsTop = H - 6 - n * ROW_H;
    const int numW = 22;
    for (int i = 0; i < n; ++i) {
        int ry = rowsTop + i * ROW_H;
        opFill(M, ry, W - 2 * M, 1, C_WHITE, A_RULE);
        opText(FONT_QUOTE, String(i + 1), M, ry + ROW_H / 2 + 1, C_DIM, ML_DATUM);
        auto l = wrap(FONT_BODY, snap.optionLabels[i].c_str(), textW - numW);
        if (l.size() == 1) {
            opText(FONT_BODY, l[0], M + numW, ry + ROW_H / 2, C_WHITE, ML_DATUM);
        } else {
            if (l.size() > 2) { l[1] = ellipsize(FONT_BODY, l[1] + " " + l[2], textW - numW); l.resize(2); }
            opText(FONT_BODY, l[0], M + numW, ry + ROW_H / 2 - 8, C_WHITE, ML_DATUM);
            opText(FONT_BODY, l[1], M + numW, ry + ROW_H / 2 + 8, C_WHITE, ML_DATUM);
        }
        hits.push_back({0, ry + 1, W, ROW_H - 1, A_CHOOSE, i, true});
    }
    opFill(M, rowsTop + n * ROW_H, W - 2 * M, 1, C_WHITE, A_RULE);
    String q = snap.mode == GameMode::EVENT ? String("What do you do?") : String(snap.headline.c_str());
    int top = rowsTop - 6 - LH_TITLE;
    opText(FONT_TITLE, ellipsize(FONT_TITLE, q, textW), M, top, C_WHITE);
    hits.push_back({0, 0, W, top, A_BACK_READ, 0, false});
    setReadingScrim(top);
    textTop = top - 2;
}

static int dirtyTop() {
    int t = min(scrim.top, H);
    for (const Op& o : ops) if (o.y0 > TOP_SCRIM_H) t = min(t, o.y0);
    return t;
}

static const char* screenName(Screen s) {
    return s == S_SCENE ? "scene" : s == S_READ ? "read" : s == S_CHOICE ? "choice" : "outcome";
}

static void show(Screen s) {
    uint32_t t0 = millis();
    int oldTop = dirtyTop();
    screen = s;
    buildScreen();
    int top = min(oldTop, dirtyTop());
    String label = String(snap.locationName.c_str()) + snap.dateLabel.c_str();
    if (label != lastLabel) { top = 0; lastLabel = label; }
    else renderRows(0, TOP_SCRIM_H);       // label rows are cheap and never overlap loops
    uint32_t ms = renderRows(top, H);
    Serial.printf("[PROTO] %s page %d: rows %d-%d in %u ms (total %u ms)\n", screenName(s), page, top, H,
                  (unsigned)ms, (unsigned)(millis() - t0));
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

static void refreshSnapshot() {
    snap = G->snapshot();
    page = 0;
}

// Guide coordinates are derived from the location percentages using the
// accepted map's 280 x 175 placement rectangle on the 320 x 240 canvas.
static int mapX(int pct) { return 20 + constrain(pct, 0, 100) * 280 / 100; }
static int mapY(int pct) { return 45 + constrain(pct, 0, 100) * 175 / 100; }
static bool mapVisible = false;

static void drawJourneyMap() {
    mapVisible = true;
    File map = SD.open("/v2/scenes/20-trail-map.raw");
    if (!map || map.size() != (uint32_t)W * H * 2) {
        if (map) map.close();
        T->fillScreen(C_BLACK);
        T->setTextFont(1); T->setTextSize(1);
        T->setTextColor(C_WHITE, C_BLACK);
        T->drawString("Map unavailable on SD card", 18, 105, 1);
        T->drawString("Tap anywhere to return", 18, 125, 1);
        Serial.println("[PROTO] map asset missing or invalid");
        return;
    }
    uint16_t* pixels = (uint16_t*)strip->getPointer();
    for (int y = 0; y < H; y += STRIP) {
        const int rows = min(STRIP, H - y);
        if (map.read((uint8_t*)pixels, rows * W * 2) != rows * W * 2) {
            map.close(); T->fillScreen(C_BLACK);
            T->setTextColor(C_WHITE, C_BLACK);
            T->drawString("Map read failed - tap to return", 18, 110, 1);
            Serial.println("[PROTO] map read failed");
            return;
        }
        T->setSwapBytes(true);
        T->pushImage(0, y, W, rows, pixels);
    }
    map.close();
    const uint16_t red = 0xB800;
    const auto& route = G->route();
    for (size_t i = 1; i < route.size(); ++i)
        T->drawLine(mapX(route[i-1].mapX), mapY(route[i-1].mapY),
                    mapX(route[i].mapX), mapY(route[i].mapY), red);
    T->setTextFont(1); T->setTextSize(1); T->setTextColor(red);
    for (size_t i = 0; i < route.size(); ++i) {
        int x = mapX(route[i].mapX), y = mapY(route[i].mapY);
        T->fillCircle(x, y, 3, red);
        if (i == G->routeIndex()) T->drawCircle(x, y, 6, red);
        int tx = i == route.size() - 1 ? x - T->textWidth(route[i].name.c_str()) : x + 5;
        T->drawString(route[i].name.c_str(), constrain(tx, 2, W - T->textWidth(route[i].name.c_str()) - 2), y + 4, 1);
        Serial.printf("[PROTO] map stop %s %d,%d\n", route[i].name.c_str(), x, y);
    }
    T->fillRect(0, 0, W, 18, C_BLACK);
    T->setTextColor(C_WHITE, C_BLACK);
    T->drawString("JOURNEY MAP", 6, 5, 1);
    T->drawString("TAP TO CLOSE", W - 78, 5, 1);
}

static void perform(const Hit& h) {
    switch (h.act) {
    case A_MAP:       drawJourneyMap(); break;
    case A_READ:      show(S_READ); break;
    case A_SCENE:     show(S_SCENE); break;
    case A_BACK_READ: show(S_READ); break;
    case A_MORE:      ++page; show(screen); break;
    case A_DECIDE:
        if (snap.optionLabels.empty()) show(S_SCENE);
        else if (snap.optionLabels.size() == 1) { G->chooseOption(0); refreshSnapshot(); show(snap.mode == GameMode::RESULT ? S_OUTCOME : S_SCENE); }
        else show(S_CHOICE);
        break;
    case A_CHOOSE:
        Serial.printf("[PROTO] choose %d: %s\n", h.idx, snap.optionLabels[h.idx].c_str());
        G->chooseOption(h.idx);
        refreshSnapshot();
        show(snap.mode == GameMode::RESULT ? S_OUTCOME : S_SCENE);
        break;
    case A_CONTINUE:
        G->chooseOption(0);
        refreshSnapshot();
        show(snap.mode == GameMode::RESULT ? S_OUTCOME : S_SCENE);
        break;
    default: break;
    }
}

// --- Touch -----------------------------------------------------------------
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

// --- Main loop ---------------------------------------------------------------
void run(TFT_eSPI& tft, GameEngine& game) {
    T = &tft; G = &game;
    Serial.println("[PROTO] v2 prototype: Laporte (cinematic style)");

    SD.end();
    uint32_t sdHz = 20000000;
    if (!cyd::sdBegin(sdHz)) { sdHz = 4000000; cyd::sdBegin(sdHz); }
    Serial.printf("[PROTO] SD at %u MHz\n", (unsigned)(sdHz / 1000000));

    for (Patch* p : patches) p->px = (uint16_t*)malloc(p->w * p->h * 2);
    strip = new TFT_eSprite(&tft);
    strip->setColorDepth(16);
    bool stripOk = strip->createSprite(W, STRIP) != nullptr;
    bgFile = SD.open("/v2/scenes/02-laporte.raw");
    bool spriteOk = loadSprite("/v2/bird.spr", birdSpr);
    if (!bgFile || !spriteOk || !stripOk) {
        tft.fillScreen(TFT_BLACK);
        tft.setTextColor(TFT_WHITE, TFT_BLACK);
        tft.drawString("Copy data/v2/ to /v2/ on the SD card", 10, 110, 2);
        Serial.printf("[PROTO] missing: bg=%d bird=%d strip=%d\n", (bool)bgFile, spriteOk, stripOk);
        for (;;) delay(1000);
    }
    tft.setSwapBytes(true);

    game.startGame();
    refreshSnapshot();
    initBirds();
    show(S_SCENE);
    Serial.printf("[PROTO] heap free=%u maxBlock=%u\n", (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getMaxAllocHeap());

    uint32_t frame = 0, statT = millis(), busyUs = 0, frames = 0;
    bool wasDown = false; int downHit = -1, upCount = 0;
    for (;;) {
        uint32_t f0 = micros();
        if (!mapVisible) {
            drawBirds(frame);
            drawSmoke(frame);
            drawWindow(frame);
        }
        busyUs += micros() - f0; ++frames;

        int tx, ty;
        bool down = touchXY(tx, ty);
        if (down) {
            upCount = 0;
            if (!wasDown) {
                wasDown = true;
                downHit = mapVisible ? -1 : hitAt(tx, ty);
                Serial.printf("[PROTO] touch %d,%d -> hit %d\n", tx, ty, downHit);
                if (downHit >= 0 && hits[downHit].pressable) setPressed(downHit);
            }
        } else if (wasDown && ++upCount >= 2) {     // released
            wasDown = false;
            if (mapVisible) { mapVisible = false; lastLabel = ""; show(screen); }
            else if (downHit >= 0) { Hit h = hits[downHit]; downHit = -1; perform(h); }
        }

        if (millis() - statT >= 5000) {
            Serial.printf("[PROTO] loops: avg %u us/frame over %u frames, heap=%u\n",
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
