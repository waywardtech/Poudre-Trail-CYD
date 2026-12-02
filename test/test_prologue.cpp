// Prologue chapter checks: loads data/ch0-prologue/ from disk and plays it.
//   cd test && make prologue
// Checks the calendar, the chapter names, the endings, and that a sensible player
// usually survives while a careless one can die. Prints a balance report.
#include "poudre_trail_engine.hpp"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <string>

static int passed = 0, failed = 0;
#define CHECK(c) do { if (c) { ++passed; } else { ++failed; std::printf("  FAIL: %s (line %d)\n", #c, __LINE__); } } while (0)

static const std::string DIR = "../data/ch0-prologue/";
static std::string slurp(const std::string& p) {   // cached: the runs reload the world often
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

// Plays one run. policy: 0 = always the first choice; 1 = pseudo-random choices;
// 2 = "careful": hunt in camp whenever meat is low, otherwise random.
struct Run { bool won; std::string ending; std::string reason; int day; int plews; };
static Run play(uint32_t seed, int policy) {
    GameEngine g;
    load(g);
    g.seed(seed);
    g.startGame();
    uint32_t r = seed * 2654435761u + 1;
    auto rnd = [&](int n) { r ^= r << 13; r ^= r >> 17; r ^= r << 5; return (int)(r % (uint32_t)n); };
    for (int step = 0; step < 400; ++step) {
        Snapshot s = g.snapshot();
        if (s.mode == GameMode::VICTORY) return {true, s.headline, "", s.day, s.resources.tradeGoods};
        if (s.mode == GameMode::GAME_OVER) return {false, "", s.body, s.day, s.resources.tradeGoods};
        switch (s.mode) {
        case GameMode::EVENT: g.chooseOption(policy == 0 ? 0 : rnd((int)s.optionLabels.size())); break;
        case GameMode::RESULT: g.chooseOption(0); break;
        case GameMode::TRADE: g.chooseOption((int)s.optionLabels.size() - 1); break;
        case GameMode::CAMP: g.chooseOption(policy == 2 && s.resources.food < 25 && s.resources.ammunition >= 2 ? 1 : 3); break;
        case GameMode::TRAVEL:
            if (policy == 2 && s.resources.food < 25 && s.resources.ammunition >= 2) g.openCamp();
            else g.travel();
            break;
        default: return {false, "", "stuck", s.day, 0};
        }
    }
    return {false, "", "too many steps", 0, 0};
}

static void trace(int policy) {
    GameEngine g; load(g); g.seed(1); g.startGame();
    for (int step = 0; step < 200; ++step) {
        Snapshot s = g.snapshot();
        std::printf("  %-12s %-9s %-30s meat %3d powder %3d health %3d horses %3d spirits %3d plews %3d\n",
                    s.dateLabel.c_str(), s.mode == GameMode::EVENT ? "event" : s.mode == GameMode::TRAVEL ? "travel" :
                    s.mode == GameMode::RESULT ? "result" : "other", s.headline.substr(0, 30).c_str(), s.resources.food,
                    s.resources.ammunition, s.resources.health, s.resources.horseCondition, s.resources.morale, s.resources.tradeGoods);
        if (s.mode == GameMode::VICTORY || s.mode == GameMode::GAME_OVER) return;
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
    CHECK(g.chapter().id == "prologue");
    CHECK(g.chapter().nameTrade == "Plews");
    CHECK(g.chapter().endings.size() == 4);
    CHECK(g.route().size() == 7);
    g.startGame();
    Snapshot s = g.snapshot();
    CHECK(s.dateLabel == "Sep 15, 1836");
    CHECK(s.resources.food == 50 && s.resources.tradeGoods == 0);
    CHECK(s.mode == GameMode::EVENT && s.headline == "The Canyon Mouth");

    std::printf("[2] the calendar crosses the new year\n");
    g.chooseOption(0);   // 1 day
    CHECK(g.snapshot().dateLabel == "Sep 16, 1836");

    std::printf("[3] saves carry the chapter id\n");
    std::string save = g.serializeSave();
    CHECK(GameEngine::chapterOfSave(save) == "prologue");
    CHECK(GameEngine::chapterOfSave("ver=2\nfood=1\n") == "1864");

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
        for (auto& d : deaths) std::printf("      lost    %-40s %d\n", d.first.c_str(), d.second);
        if (policy == 0) CHECK(wins == n);            // the first choices are the steady path
        if (policy == 2) CHECK(wins * 100 / n >= 60); // a careful player usually lives
        if (policy == 1) CHECK(wins < n);             // carelessness can kill
    }
    Run first = play(1, 0);
    std::printf("  first-choice run ends %s on day %d with %d plews\n", first.ending.c_str(), first.day, first.plews);

    std::printf("\n%d passed, %d failed\n", passed, failed);
    return failed ? 1 : 0;
}
