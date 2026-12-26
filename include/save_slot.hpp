#pragma once

static constexpr const char* SAVE_PATH = "/saves/slot1.sav";
static constexpr const char* SAVE_TEMP = "/saves/slot1.tmp";
static constexpr const char* SAVE_BACKUP = "/saves/slot1.bak";

template<class Disk, class Text, class Reader>
bool writeSave(Disk& disk, const Text& text, Reader readBack) {
    if (text.length() == 0) return false;
    if (disk.exists(SAVE_TEMP) && !disk.remove(SAVE_TEMP)) return false;
    auto f = disk.open(SAVE_TEMP, "w");
    if (!f) return false;
    const auto written = f.print(text);
    f.close();
    if (written != text.length() || readBack(SAVE_TEMP) != text) return false;

    // Leave the last complete save available across a failed or interrupted rename.
    const bool hadSave = disk.exists(SAVE_PATH);
    if (hadSave) {
        if (disk.exists(SAVE_BACKUP) && !disk.remove(SAVE_BACKUP)) return false;
        if (!disk.rename(SAVE_PATH, SAVE_BACKUP)) return false;
    }
    if (disk.rename(SAVE_TEMP, SAVE_PATH)) return true;
    if (hadSave) disk.rename(SAVE_BACKUP, SAVE_PATH);
    return false;
}
