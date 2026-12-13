#include <cstdio>
#include <unordered_set>

int main() {
    std::unordered_set<long long> seen;
    seen.reserve(4096);
    long long x = 0;
    long long y = 0;
    int moves = 0;
    const long long origin = 1024LL * 4096 + 1024;
    seen.insert(origin);
    char c = 0;
    while (std::scanf(" %c", &c) == 1) {
        if (c == 'Q') {
            if (moves == 0) {
                break;
            }
            std::printf("%d\n", moves - static_cast<int>(seen.size()) + 1);
            seen.clear();
            seen.insert(origin);
            x = 0;
            y = 0;
            moves = 0;
        } else if (c == 'U' || c == 'D' || c == 'L' || c == 'R') {
            if (c == 'U') {
                ++y;
            } else if (c == 'D') {
                --y;
            } else if (c == 'L') {
                --x;
            } else {
                ++x;
            }
            ++moves;
            seen.insert((x + 1024) * 4096 + (y + 1024));
        }
    }
    return 0;
}
