#include <cstdio>
#include <string>
#include <vector>

int main() {
    int padSize = 0;
    if (std::scanf("%d", &padSize) != 1) {
        return 0;
    }
    std::vector<int> pad;
    if (padSize > 0) {
        pad.resize(static_cast<std::size_t>(padSize));
    }
    for (int index = 0; index < padSize; ++index) {
        if (std::scanf("%d", &pad[static_cast<std::size_t>(index)]) != 1) {
            return 0;
        }
    }
    std::size_t cursor = 0;
    std::string word;
    int next = std::getchar();
    while (next != EOF) {
        if (next == ' ' || next == '\n' || next == '\r' || next == '\t') {
            next = std::getchar();
            continue;
        }
        word.clear();
        while (next != EOF && next != ' ' && next != '\n' && next != '\r' && next != '\t') {
            word.push_back(static_cast<char>(next));
            next = std::getchar();
        }
        if (word == "-1") {
            break;
        }
        for (char &letter : word) {
            int shift = 0;
            if (!pad.empty()) {
                shift = pad[cursor % pad.size()];
                ++cursor;
            }
            letter = static_cast<char>('a' + (letter - 'a' + shift) % 26);
        }
        std::printf("%s\n", word.c_str());
    }
    return 0;
}
