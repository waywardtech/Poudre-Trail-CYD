// The Postlog, The Door: loads data/ch5-postlog/ from disk and plays it.
//   cd test && make postlog          (./test_postlog 0 prints a first-choice trace)
// Checks the calendar against the record (Sand Creek's news in December 1864,
// Julesburg in February 1865, Friday's band leaving in 1869, the order in 1878,
// Janis's death in 1890) and that it ends today; that the flags carried from earlier
// chapters change Friday's goodbye, the order and the ending; and that nobody is lost.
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

static const std::string DIR = "../data/ch5-postlog/";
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
static Run play(uint32_t seed, int policy, const std::set<std::string>& carry = {}) {
    GameEngine g; load(g); g.setCarriedFlags(carry); g.seed(seed); g.startGame();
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

// What a run with these carried flags sees: the body of the first event titled `head`.
static std::string bodyOf(const std::set<std::string>& carry, const std::string& head, std::string* ending = nullptr) {
    GameEngine g; load(g); g.setCarriedFlags(carry); g.seed(3); g.startGame();
    std::string found;
    for (int step = 0; step < 300; ++step) {
        Snapshot s = g.snapshot();
        if (s.mode == GameMode::EVENT && s.headline == head && found.empty()) found = s.body;
        if (s.mode == GameMode::VICTORY) { if (ending) *ending = s.body; break; }
        if (s.mode == GameMode::GAME_OVER) break;
        if (s.mode == GameMode::TRAVEL) g.travel(); else g.chooseOption(0);
    }
    return found;
}

int main(int argc, char** argv) {
    if (argc > 1) { trace(std::atoi(argv[1])); return 0; }
    std::printf("[1] the chapter loads with its own names and calendar\n");
    GameEngine g;
    CHECK(load(g));
    CHECK(g.chapter().id == "postlog");
    CHECK(g.chapter().endings.size() == 1);
    CHECK(g.route().size() == 6);
    g.startGame();
    CHECK(g.snapshot().dateLabel == "Dec 20, 1864");
    CHECK(g.snapshot().headline == "Before You Go On");

    std::printf("[2] the calendar follows the record, and ends today\n");
    Run first = play(7, 0);
    for (auto& e : first.dates) std::printf("      %-28s %s\n", e.first.c_str(), e.second.c_str());
    auto d = [&](const char* h) { return first.dates.count(h) ? first.dates[h] : std::string("?"); };
    auto year = [&](const char* h) { std::string s = d(h); return s.size() >= 4 ? std::atoi(s.c_str() + s.size() - 4) : 0; };
    auto mon = [&](const char* h) { return d(h).substr(0, 3); };
    CHECK(year("Sand Creek") == 1864 && mon("Sand Creek") == "Dec");
    CHECK(year("Julesburg Burns") == 1865 && mon("Julesburg Burns") == "Feb");
    CHECK(year("Dinner at the Station") == 1865 && mon("Dinner at the Station") == "Jun");
    CHECK(year("The County Seat") == 1868);
    CHECK(year("Friday's Band Leaves") == 1869);
    CHECK(year("Washington") == 1872 && (mon("Washington") == "Jun" || mon("Washington") == "Jul" || mon("Washington") == "Aug"));
    CHECK(year("The First Train") == 1877 && (mon("The First Train") == "Sep" || mon("The First Train") == "Oct"));
    CHECK(year("The Order") == 1878);
    CHECK(year("Pine Ridge") == 1878);
    CHECK(year("1890") == 1890);
    CHECK(year("The Cabin Today") >= 2025);
    CHECK(first.won && first.ending == "The Door");

    std::printf("[3] the flags the player carried change what they see\n");
    CHECK(bodyOf({"stood_with_friday_1864"}, "Friday's Band Leaves").find("You stood at the gate") != std::string::npos);
    CHECK(bodyOf({"gathering_guest"}, "Friday's Band Leaves").find("camp circle") != std::string::npos);
    CHECK(bodyOf({}, "Friday's Band Leaves").find("from the road") != std::string::npos);
    CHECK(bodyOf({"false_promise"}, "The Order").find("promised") != std::string::npos);
    CHECK(bodyOf({}, "The Order").find("promised") == std::string::npos);
    std::string end;
    bodyOf({"believed_cody", "stood_with_friday_1864", "map_true"}, "The Order", &end);
    CHECK(end.find("Buffalo Bill") != std::string::npos && end.find("camp gate") != std::string::npos
          && end.find("Ames's map") != std::string::npos && end.find("History:") != std::string::npos);
    std::string plainEnd;
    bodyOf({}, "The Order", &plainEnd);
    CHECK(plainEnd.find("Buffalo Bill") == std::string::npos);

    std::printf("[4] playthroughs: nobody is lost in the Postlog\n");
    const char* names[] = {"first choice", "random", "careful", "last choice"};
    for (int policy = 0; policy < 4; ++policy) {
        int wins = 0, n = 300;
        for (int i = 0; i < n; ++i) wins += play(1000 + i, policy).won ? 1 : 0;
        std::printf("  %-12s reached the end %3d/%d\n", names[policy], wins, n);
        CHECK(wins == n);
    }

    std::printf("\n%d passed, %d failed\n", passed, failed);
    return failed ? 1 : 0;
}
