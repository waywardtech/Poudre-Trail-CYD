// Part One, Colona: loads data/ch2-colona/ from disk and plays it.
//   cd test && make colona          (./test_colona 0 prints a first-choice trace)
// Checks the calendar against the record (October 1858 start, Greeley in Denver in
// June 1859, the town company in 1860, the Fort Wise news in spring 1861), that the
// gathering at the Council Tree opens only with the Arapaho's trust, that long
// stretches at home do not eat the wagon's food, and the chapter's balance.
#include "poudre_trail_engine.hpp"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

static int passed = 0, failed = 0;
#define CHECK(c) do { if (c) { ++passed; } else { ++failed; std::printf("  FAIL: %s (line %d)\n", #c, __LINE__); } } while (0)

static const std::string DIR = "../data/ch2-colona/";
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

struct Run { bool won; std::string ending, reason; int day; std::map<std::string, std::string> dates; };
// policy: 0 = first choice; 1 = random; 2 = careful (camp to hunt or rest when low); 3 = always the last choice
static Run play(uint32_t seed, int policy) {
    GameEngine g; load(g); g.seed(seed); g.startGame();
    uint32_t r = seed * 2654435761u + 1;
    auto rnd = [&](int n) { r ^= r << 13; r ^= r >> 17; r ^= r << 5; return (int)(r % (uint32_t)n); };
    Run run{false, "", "", 0, {}};
    for (int step = 0; step < 600; ++step) {
        Snapshot s = g.snapshot();
        if (s.mode == GameMode::EVENT && !run.dates.count(s.headline)) run.dates[s.headline] = s.dateLabel;
        if (s.mode == GameMode::VICTORY) { run.won = true; run.ending = s.headline; run.day = s.day; return run; }
        if (s.mode == GameMode::GAME_OVER) { run.reason = s.body; run.day = s.day; return run; }
        const Resources& x = s.resources;
        bool hungry = x.food < 60 && x.ammunition >= 3, worn = x.health < 30 || x.horseCondition < 30;
        int n = (int)s.optionLabels.size();
        switch (s.mode) {
        case GameMode::EVENT: g.chooseOption(policy == 0 ? 0 : policy == 3 ? n - 1 : rnd(n)); break;
        case GameMode::RESULT: g.chooseOption(0); break;
        case GameMode::TRADE: g.chooseOption(n - 1); break;
        case GameMode::CAMP: g.chooseOption(policy == 2 && hungry ? 1 : policy == 2 && worn ? 0 : 3); break;
        case GameMode::TRAVEL:
            if (policy == 2 && (hungry || worn) && x.food > 0) g.openCamp();
            else g.travel();
            break;
        default: run.reason = "stuck"; return run;
        }
    }
    run.reason = "too many steps";
    return run;
}

static void trace(int policy) {
    GameEngine g; load(g); g.seed(1); g.startGame();
    for (int step = 0; step < 300; ++step) {
        Snapshot s = g.snapshot();
        std::printf("  %-13s %-7s %-28s food %4d goods %3d oxen %3d health %3d spirits %3d  J %3d F %3d T %3d\n",
                    s.dateLabel.c_str(), s.mode == GameMode::EVENT ? "event" : s.mode == GameMode::TRAVEL ? "travel" :
                    s.mode == GameMode::RESULT ? "result" : "other", s.headline.substr(0, 28).c_str(), s.resources.food,
                    s.resources.tradeGoods, s.resources.horseCondition, s.resources.health, s.resources.morale,
                    s.resources.repJanis, s.resources.repFriday, s.resources.repMason);
        if (s.mode == GameMode::VICTORY || s.mode == GameMode::GAME_OVER) { std::printf("  %s\n", s.body.c_str()); return; }
        int n = (int)s.optionLabels.size();
        if (s.mode == GameMode::EVENT) g.chooseOption(policy < n ? policy : n - 1);
        else if (s.mode == GameMode::RESULT) g.chooseOption(0);
        else if (s.mode == GameMode::TRAVEL) g.travel();
        else if (s.mode == GameMode::TRADE) g.chooseOption(n - 1);
        else return;
    }
}

int main(int argc, char** argv) {
    if (argc > 1) { trace(std::atoi(argv[1])); return 0; }
    std::printf("[1] the chapter loads with its own names and calendar\n");
    GameEngine g;
    CHECK(load(g));
    CHECK(g.chapter().id == "colona");
    CHECK(g.chapter().nameHorses == "Oxen" && g.chapter().repC == "Town");
    CHECK(g.chapter().homeDays == 20);
    CHECK(g.chapter().endings.size() == 4);
    CHECK(g.route().size() == 7);
    g.startGame();
    CHECK(g.snapshot().dateLabel == "Oct 20, 1858");
    CHECK(g.snapshot().headline == "Two Ways to Haul");

    std::printf("[2] the calendar follows the record\n");
    Run first = play(7, 0);
    for (auto& e : first.dates) std::printf("      %-28s %s\n", e.first.c_str(), e.second.c_str());
    auto d = [&](const char* h) { return first.dates.count(h) ? first.dates[h] : std::string("?"); };
    auto ends = [](const std::string& s, const char* t) { return s.size() >= 4 && s.substr(s.size() - 4) == t; };
    CHECK(ends(d("Pikes Peak or Busted"), "1859"));
    CHECK(d("The Editor").substr(0, 3) == "Jun" && ends(d("The Editor"), "1859"));
    CHECK(ends(d("The Town Company"), "1860"));
    CHECK(ends(d("Behind the Counter"), "1860"));
    CHECK((d("The Treaty on the Arkansas").substr(0, 3) == "Mar" || d("The Treaty on the Arkansas").substr(0, 3) == "Apr")
          && ends(d("The Treaty on the Arkansas"), "1861"));   // ends before Part Two opens in late April 1861

    std::printf("[3] long stretches at home do not eat the wagon's food\n");
    {
        GameEngine a; load(a); a.startGame();
        int food = a.snapshot().resources.food;
        a.chooseOption(0); a.chooseOption(0);   // a one-day choice eats a day's food
        CHECK(a.snapshot().resources.food == food - 4);
    }

    std::printf("[4] the gathering opens only with the Arapaho's trust\n");
    CHECK(first.dates.count("An Invitation") && first.dates.count("In the Plum Thicket") && !first.dates.count("From the Road"));
    Run last = play(7, 3);   // the last choice: no trust earned
    CHECK(!last.dates.count("An Invitation") && !last.dates.count("Beneath the Tree"));
    CHECK(last.dates.count("From the Road") > 0);

    std::printf("[5] playthroughs\n");
    const char* names[] = {"first choice", "random", "careful", "last choice"};
    for (int policy = 0; policy < 4; ++policy) {
        int wins = 0, n = 300, guests = 0;
        std::map<std::string, int> endings, deaths;
        for (int i = 0; i < n; ++i) {
            Run run = play(1000 + i, policy);
            if (run.won) { ++wins; ++endings[run.ending]; }
            else ++deaths[run.reason.substr(0, 40)];
            guests += run.dates.count("An Invitation") ? 1 : 0;
        }
        std::printf("  %-12s survived %3d/%d, invited to the gathering %d\n", names[policy], wins, n, guests);
        for (auto& e : endings) std::printf("      ending  %-26s %d\n", e.first.c_str(), e.second);
        for (auto& x : deaths) std::printf("      lost    %-40s %d\n", x.first.c_str(), x.second);
        if (policy == 0) CHECK(wins == n);
        if (policy == 2) CHECK(wins * 100 / n >= 75);
        if (policy == 1) CHECK(wins < n);
    }

    std::printf("\n%d passed, %d failed\n", passed, failed);
    return failed ? 1 : 0;
}
