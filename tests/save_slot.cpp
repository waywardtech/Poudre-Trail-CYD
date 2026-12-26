#include "save_slot.hpp"
#include <cassert>
#include <map>
#include <string>

struct Card {
    std::map<std::string, std::string> files;
    bool shortWrite = false, rejectOpen = false, rejectCommit = false, rejectRollback = false;
    bool exists(const char* name) { return files.count(name) != 0; }
    bool remove(const char* name) { return files.erase(name) == 1; }
    bool rename(const char* from, const char* to) {
        if (from == SAVE_TEMP && rejectCommit) return false;
        if (from == SAVE_BACKUP && rejectRollback) return false;
        if (!exists(from) || exists(to)) return false;
        files[to] = files.at(from);
        return remove(from);
    }
    struct Handle {
        Card& card;
        explicit operator bool() const { return !card.rejectOpen; }
        size_t print(const std::string& text) {
            card.files[SAVE_TEMP] = card.shortWrite ? text.substr(0, 1) : text;
            return card.files.at(SAVE_TEMP).size();
        }
        void close() {}
    };
    Handle open(const char* path, const char*) { assert(path == SAVE_TEMP); return {*this}; }
};

int main() {
    Card card;
    auto read = [&](const char* path) { return card.files.at(path); };
    const std::string data = "journey";
    card.files[SAVE_PATH] = "old";
    card.rejectOpen = true;
    assert(!writeSave(card, data, read));
    card.rejectOpen = false;
    card.shortWrite = true;
    assert(!writeSave(card, data, read));
    card.shortWrite = false;
    assert(!writeSave(card, data, [](const char*) { return std::string("wrong"); }));
    assert(read(SAVE_PATH) == "old");
    card.rejectCommit = true;
    assert(!writeSave(card, data, read));
    assert(read(SAVE_PATH) == "old");
    card.rejectRollback = true;
    assert(!writeSave(card, data, read));
    assert(!card.exists(SAVE_PATH) && read(SAVE_BACKUP) == "old");
    card.rejectCommit = false;
    assert(writeSave(card, data, read));
    assert(read(SAVE_PATH) == data && read(SAVE_BACKUP) == "old");
    assert(writeSave(card, std::string("later"), read));
    assert(read(SAVE_PATH) == "later" && read(SAVE_BACKUP) == data);
}
