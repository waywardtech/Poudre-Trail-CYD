#pragma once
#include <cstdint>
#include <deque>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

enum class GameMode {
    TITLE,
    TRAVEL,
    EVENT,
    RESULT,   // outcome of the last choice; "Continue" advances the queue
    TRADE,
    CAMP,     // rest / hunt / load / back
    VICTORY,
    GAME_OVER
};

struct Resources {
    int food = 100, ammunition = 20, medicine = 2, tradeGoods = 6;
    int horseCondition = 100, morale = 70, health = 85;
    int repJanis = 0, repFriday = 0, repMason = 0;
};

struct Location {
    std::string id;
    std::string name;
    std::string summary;
    int milesFromStart = 0;
    bool hasTradingPost = false;
    std::string image;
    int mapX = 50, mapY = 50;   // 0..100, stylised trail-map position
};

struct Choice {
    std::string label;
    std::string resultText;
    int foodDelta = 0;
    int ammunitionDelta = 0;
    int medicineDelta = 0;
    int tradeGoodsDelta = 0;
    int horseConditionDelta = 0;
    int moraleDelta = 0;
    int healthDelta = 0;
    int repJanisDelta = 0;
    int repFridayDelta = 0;
    int repMasonDelta = 0;
    int daysDelta = 0;
    std::string setFlag;        // one or more flags, comma separated
};

struct Event {
    std::string id;
    std::string locationId;
    std::string title;
    std::string body;
    std::string bodyFile;
    std::string imagePath;
    std::string kind;           // story | trail | timed:N
    std::string requiresFlag;   // "a&!b&c|d" = a AND (NOT b) AND (c OR d)
    int minDay = 0;             // timed events fire on arrival once day >= minDay
    std::vector<Choice> choices;
};

struct TradeOffer {
    std::string locationId;
    std::string label;
    int foodDelta = 0;
    int ammunitionDelta = 0;
    int medicineDelta = 0;
    int tradeGoodsDelta = 0;
    int horseDelta = 0;
    int moraleDelta = 0;
    int healthDelta = 0;
    int repJanisDelta = 0;
    int repFridayDelta = 0;
    int repMasonDelta = 0;
    std::string resultText;
};

struct Snapshot {
    GameMode mode = GameMode::TITLE;
    Resources resources;
    int day = 1;
    std::string dateLabel;      // e.g. "May 12, 1864"
    std::string locationId;
    std::string locationName;
    std::string locationSummary;
    int locationIndex = 0;
    int locationCount = 0;
    std::string headline;
    std::string body;
    std::string imagePath;
    std::string footer;
    std::vector<std::string> optionLabels;
    std::string reputationSummaryJanis;
    std::string reputationSummaryFriday;
    std::string reputationSummaryMason;
    // What the last choice did, for the outcome screen (empty when nothing changed):
    std::string outcomeSupplies;   // the choice's own costs and gains: "Food -20, Goods +3"
    std::string outcomeStanding;   // "Friday +5, now Open; Janis -2"
    std::string outcomeTime;       // "3 days pass; Food -9" or "About 6 months pass"
    bool outcomeRemembered = false;   // it set something a later scene, chapter or ending reads
    std::string travelNote;        // after a journey, until the next choice: "4 days on the road: Food -16, Oxen -8"
};

// A chapter is one journey. Its world (stops, events, trades) comes from the CSVs;
// its calendar, names, rules and endings come from chapter.txt (key = value lines,
// see loadChapter). The defaults are the 1864 journey, so a world without a
// chapter.txt plays exactly as before.
struct ChapterEnding { std::string when, title, body; };   // when: a flag expression

struct Chapter {
    std::string id = "1864";
    std::string title = "Poudre Trail";
    std::string intro = "Cache la Poudre valley, May 1864. The river is rising, the army is coming, and every map is a promise to someone. Who draws it when the water falls?";
    int startYear = 1864, startMonth = 5, startDay = 12;
    Resources start;
    std::string nameFood = "Food", nameAmmo = "Ammo", nameMedicine = "Medicine", nameTrade = "Trade goods",
                nameHorses = "Horses", nameMorale = "Morale", nameHealth = "Health";
    std::string repA = "Janis", repB = "Friday", repC = "Mason";   // the three standings
    int foodPerDay = 9, milesPerDay = 5, trailChance = 55, hungerHealth = 3, horseWear = 2;
    int homeDays = 0;      // a choice taking this many days or more passes at home: no food eaten (0 = off)
    int huntAmmo = 3, huntSuccess = 70, huntFood = 16;
    bool contradiction = true;          // the 1864 "both ledgers" flag
    std::string startFooter = "Laporte, May 1864.";
    std::string whyFood = "The food ran out miles from anyone who could spare more. Your household can go no farther.";
    std::string whyHealth = "Sickness and exhaustion finished what the road started. Your household can go no farther.";
    std::string whyHorses = "The horses gave out on the road. Without them the wagon, and the journey, ends here.";
    std::string whyMorale = "Nobody has the heart for another mile. Your household turns back toward Laporte.";
    std::string lostTitle = "Journey Lost";
    std::string campBody = "Resting restores health, horses and spirits, but costs a day of food. Hunting costs 3 ammunition and a day, and may find game.";
    std::string campRest = "A day of rest. The horses graze, the wagon gets mended, and nobody has to be anywhere.";
    std::string huntGood = "Quiet work and a steady hand. You carry meat back to camp.";
    std::string huntBad = "The game kept its distance all day. You return with little but sore feet.";
    std::string tradeTitle = "Trading Post";
    std::string tradeBody = "Supplies and favors are priced differently in each place. Spend carefully.";
    std::string titleImage = "art/title.gif", campImage = "art/night_camp.gif",
                victoryImage = "art/fort_collins.gif", lostImage = "art/night_camp.gif";
    std::vector<ChapterEnding> endings;  // first match wins; none = the built-in 1864 endings
    std::vector<ChapterEnding> codas;    // every match adds its body to the ending
    std::string history;                 // added last
    std::set<std::string> remembered;    // flags something later reads (chapter.txt "remembered = a, b")
};

class GameEngine {
public:
    using BodyReader = std::function<std::string(const std::string&)>;

    GameEngine();

    // Replace the world with CSV content. readBody maps a bodyFile path
    // (e.g. "events/janis_store.txt") to its text. On failure the previous
    // world is kept and false is returned.
    bool loadFromText(const std::string& locationsCsv,
                      const std::string& eventsCsv,
                      const std::string& tradesCsv,
                      const BodyReader& readBody,
                      std::string* errorOut = nullptr);

    // Re-load the world compiled into the firmware (world_data.hpp).
    bool loadEmbeddedWorld();
    // Free the current world's memory before loading another (it must be reloaded after).
    void unloadWorld();

    // Apply a chapter.txt after loadFromText (which resets to the 1864 defaults).
    // Unknown keys are ignored; returns false only if the text is empty.
    bool loadChapter(const std::string& text, std::string* errorOut = nullptr);
    const Chapter& chapter() const { return chapter_; }
    // The chapter id a save file was made in ("1864" for saves without one).
    static std::string chapterOfSave(const std::string& saveText);

    void seed(uint32_t s) { rng_ = s ? s : 1u; }
    void startGame();
    void travel();                                    // advance to next route stop
    void travelTo(const std::string& nextLocationId); // no-op in VICTORY/GAME_OVER
    void chooseOption(int index);   // EVENT choice, TRADE offer, RESULT continue, CAMP action
    void openTrade();
    void openCamp();
    void closeCamp();

    Snapshot snapshot() const;
    const std::vector<Location>& route() const { return locations_; }
    size_t routeIndex() const { return routeIndex_; }
    bool hasFlag(const std::string& f) const;
    const std::set<std::string>& flags() const { return flags_; }
    // Flags brought in from an earlier chapter: startGame begins with them. Saves keep them.
    void setCarriedFlags(const std::set<std::string>& f) { carried_ = f; }

    std::string serializeSave() const;
    bool loadSaveText(const std::string& text, std::string* errorOut = nullptr);

private:
    void buildMinimalWorld();
    void arriveAtStop(bool rollTrailEvent);
    void advanceQueue();
    void finishJourney();
    void advanceDays(int n);
    void applyDeltas(int food, int ammo, int med, int trade, int horse, int morale,
                     int health, int rj, int rf, int rm);
    bool flagExpr(const std::string& expr) const;
    bool eventEligible(const Event& ev) const;
    const Event* findEvent(const std::string& id) const;
    uint32_t nextRand();
    void evaluateReputation();
    void clampResources();
    std::string repLabel(int value, bool third) const;
    std::string dateLabel() const;
    std::string deltaSummary(const Resources& before) const;
    const Location* findLocation(const std::string& id) const;

    GameMode mode_ = GameMode::TITLE;
    Chapter chapter_;
    Resources resources_;
    std::vector<Location> locations_;
    std::vector<std::string> route_;
    size_t routeIndex_ = 0;
    int day_ = 1;
    std::vector<Event> events_;
    std::map<std::string, std::vector<TradeOffer>> trades_;
    std::set<std::string> flags_;
    std::set<std::string> carried_;
    std::set<std::string> seen_;
    std::deque<std::string> pending_;
    const Event* currentEvent_ = nullptr;
    std::vector<TradeOffer> currentTrades_;
    std::string footer_;
    std::string resultTitle_, resultText_, resultImage_;
    std::string outSupplies_, outStanding_, outTime_, travelNote_;
    bool outRemembered_ = false;
    void clearOutcome() { outSupplies_.clear(); outStanding_.clear(); outTime_.clear(); outRemembered_ = false; }
    std::string diffText(const Resources& a, const Resources& b, bool supplies, bool standing) const;
    std::string gameOverReason_;
    std::string endingTitle_, endingBody_;
    uint32_t rng_ = 0x9E3779B9u;
};
