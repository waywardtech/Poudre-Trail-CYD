// Interlude chapter checks: loads data/ch1-interlude/ from disk and plays it.
//   cd test && make interlude          (./test_interlude 0 prints a first-choice trace)
// Checks the calendar against the record (claim June 1844, Kearny June 1845, Parkman
// June 1846, Horse Creek September 1851), that flags carried from the Prologue change
// the story, and the balance of a short, quiet chapter.
#include "poudre_trail_engine.hpp"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>

static int passed = 0, failed = 0;
#define CHECK(c) do { if (c) { ++passed; } else { ++failed; std::printf("  FAIL: %s (line %d)\n", #c, __LINE__); } } while (0)

static const std::string DIR = "../data/ch1-interlude/";
static std::string slurp(const std::string& p) {
    static std::map<std::string, std::string> cache;
    auto it = cache.find(p);
    if (it != cache.end()) return it->second;
    std::ifstream f(p, std::ios::binary);
    std::stringstream ss; ss << f.rdbuf();
    return cache[p] = ss.str();
}

static bool load(GameEngine& g) {
    std::string err;
    bool ok = g.loadFromText(slurp(DIR + "locations.csv"), slurp(DIR + "events.csv"), slurp(DIR + "trades.csv"),
                             [](const std::string& p) { return slurp(DIR + p); }, &err);
    if (!ok) std::printf("  load error: %s\n", err.c_str());
    return ok && g.loadChapter(slurp(DIR + "chapter.txt"));
}

struct Run { bool won; std::string ending; std::string reason; int day; std::set<std::string> events; };
// policy: 0 = always the first choice; 1 = random; 2 = careful (rest when horses or health are low)
static Run play(uint32_t seed, int policy, const std::set<std::string>& carried = {}) {
    GameEngine g;
    load(g);
    g.setCarriedFlags(carried);
    g.seed(seed);
    g.startGame();
    uint32_t r = seed * 2654435761u + 1;
    auto rnd = [&](int n) { r ^= r << 13; r ^= r >> 17; r ^= r << 5; return (int)(r % (uint32_t)n); };
    Run run{false, "", "", 0, {}};
    for (int step = 0; step < 400; ++step) {
        Snapshot s = g.snapshot();
        if (s.mode == GameMode::EVENT) run.events.insert(s.headline);
        if (s.mode == GameMode::VICTORY) { run.won = true; run.ending = s.headline; run.day = s.day; return run; }
        if (s.mode == GameMode::GAME_OVER) { run.reason = s.body; run.day = s.day; return run; }
        bool low = s.resources.horseCondition < 25 || s.resources.health < 25;
        switch (s.mode) {
        case GameMode::EVENT: g.chooseOption(policy == 0 ? 0 : rnd((int)s.optionLabels.size())); break;
        case GameMode::RESULT: g.chooseOption(0); break;
        case GameMode::TRADE: g.chooseOption((int)s.optionLabels.size() - 1); break;
        case GameMode::CAMP: g.chooseOption(policy == 2 && low ? 0 : 3); break;
        case GameMode::TRAVEL:
            if (policy == 2 && low && s.resources.food > 0) g.openCamp();
            else g.travel();
            break;
        default: run.reason = "stuck"; return run;
        }
    }
    run.reason = "too many steps";
    return run;
}

// The date shown when each event first appears, on the first-choice path.
static std::map<std::string, std::string> datesOfEvents() {
    std::map<std::string, std::string> out;
    GameEngine g; load(g); g.seed(7); g.startGame();
    for (int step = 0; step < 200; ++step) {
        Snapshot s = g.snapshot();
        if (s.mode == GameMode::EVENT && !out.count(s.headline)) out[s.headline] = s.dateLabel;
        if (s.mode == GameMode::VICTORY || s.mode == GameMode::GAME_OVER) break;
        if (s.mode == GameMode::TRAVEL) g.travel(); else g.chooseOption(0);
    }
    return out;
}

static void trace(int policy) {
    GameEngine g; load(g); g.seed(1); g.startGame();
    for (int step = 0; step < 200; ++step) {
        Snapshot s = g.snapshot();
        std::printf("  %-13s %-7s %-28s prov %3d powder %3d robes %3d horses %3d health %3d spirits %3d\n",
                    s.dateLabel.c_str(), s.mode == GameMode::EVENT ? "event" : s.mode == GameMode::TRAVEL ? "travel" :
                    s.mode == GameMode::RESULT ? "result" : "other", s.headline.substr(0, 28).c_str(), s.resources.food,
                    s.resources.ammunition, s.resources.tradeGoods, s.resources.horseCondition, s.resources.health,
                    s.resources.morale);
        if (s.mode == GameMode::VICTORY || s.mode == GameMode::GAME_OVER) { std::printf("  %s\n", s.body.c_str()); return; }
        if (s.mode == GameMode::EVENT) g.chooseOption(policy);
        else if (s.mode == GameMode::RESULT) g.chooseOption(0);
        else if (s.mode == GameMode::TRAVEL) g.travel();
        else if (s.mode == GameMode::TRADE) g.chooseOption((int)s.optionLabels.size() - 1);
        else return;
    }
}

int main(int argc, char** argv) {
    if (argc > 1) { trace(std::atoi(argv[1])); return 0; }
    std::printf("[1] the chapter loads with its own names and calendar\n");
    GameEngine g;
    CHECK(load(g));
    CHECK(g.chapter().id == "interlude");
    CHECK(g.chapter().nameTrade == "Robes" && g.chapter().repA == "Nicholas");
    CHECK(g.chapter().endings.size() == 3);
    CHECK(g.route().size() == 7);
    g.startGame();
    Snapshot s = g.snapshot();
    CHECK(s.dateLabel == "May 30, 1844");
    CHECK(s.mode == GameMode::EVENT && s.headline == "Eight Years On");

    std::printf("[2] the calendar follows the record\n");
    auto d = datesOfEvents();
    auto year = [&](const char* h) { return d.count(h) ? d[h].substr(d[h].size() - 4) : std::string("?"); };
    auto month = [&](const char* h) { return d.count(h) ? d[h].substr(0, 3) : std::string("?"); };
    for (auto& e : d) std::printf("      %-28s %s\n", e.first.c_str(), e.second.c_str());
    CHECK(d["June 1, 1844"] == "Jun 1, 1844");
    CHECK(month("The Colonel's Council") == "Jun" && year("The Colonel's Council") == "1845");
    CHECK(year("First Elk Woman") == "1846");
    CHECK(month("The Man With the Notebook") == "Jun" && year("The Man With the Notebook") == "1846");
    CHECK(year("Showing Her the River") == "1846");
    CHECK(month("The Great Council") == "Sep" && year("The Great Council") == "1851");
    CHECK(month("The Paper") == "Sep" && year("The Paper") == "1851");

    std::printf("[3] flags carried from the Prologue change the story\n");
    Run plain = play(5, 0), cache = play(5, 0, {"cache_recovered", "met_friday_boy"}), grave = play(5, 0, {"father_died"});
    CHECK(plain.won && cache.won && grave.won);
    CHECK(plain.events.count("Eight Years On") && plain.events.count("Showing Her the River"));
    {
        GameEngine a; load(a); a.setCarriedFlags({"cache_recovered"}); a.startGame();
        CHECK(a.hasFlag("cache_recovered"));
        a.chooseOption(0); a.chooseOption(0); a.travel();      // the ridge, its result, on to the bottom
        CHECK(a.snapshot().body.find("The cache") != std::string::npos);
        std::string save = a.serializeSave();
        GameEngine b; load(b);
        CHECK(b.loadSaveText(save) && b.hasFlag("cache_recovered"));
        b.startGame();                                        // "play this chapter again" keeps them
        CHECK(b.hasFlag("cache_recovered"));
    }
    {
        GameEngine a; load(a); a.setCarriedFlags({"father_died"}); a.startGame();
        CHECK(a.snapshot().body.find("buried your father") != std::string::npos);
    }

    std::printf("[4] playthroughs\n");
    const char* names[] = {"first choice", "random", "careful"};
    for (int policy = 0; policy < 3; ++policy) {
        int wins = 0, n = 300, daySum = 0;
        std::map<std::string, int> endings, deaths;
        for (int i = 0; i < n; ++i) {
            Run run = play(1000 + i, policy);
            if (run.won) { ++wins; ++endings[run.ending]; daySum += run.day; }
            else ++deaths[run.reason.substr(0, 40)];
        }
        std::printf("  %-12s survived %3d/%d, average %d days\n", names[policy], wins, n, wins ? daySum / wins : 0);
        for (auto& e : endings) std::printf("      ending  %-26s %d\n", e.first.c_str(), e.second);
        for (auto& x : deaths) std::printf("      lost    %-40s %d\n", x.first.c_str(), x.second);
        if (policy == 0) CHECK(wins == n);             // the first choices are the steady path
        if (policy == 2) CHECK(wins * 100 / n >= 85);  // a quiet chapter: a careful player nearly always lives
        if (policy == 1) CHECK(wins * 100 / n >= 50);  // and even a careless one usually does
    }

    std::printf("\n%d passed, %d failed\n", passed, failed);
    return failed ? 1 : 0;
}
