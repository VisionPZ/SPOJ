#include <algorithm>
#include <cstdio>
#include <map>

int main() {
    int tests = 0;
    if (std::scanf("%d", &tests) != 1) {
        return 0;
    }
    while (tests-- > 0) {
        int count = 0;
        if (std::scanf("%d", &count) != 1) {
            return 0;
        }
        std::map<int, int> frequency;
        for (int index = 0; index < count; ++index) {
            int value = 0;
            if (std::scanf("%d", &value) != 1) {
                return 0;
            }
            ++frequency[value];
        }
        int pairs = 0;
        for (auto entry = frequency.begin(); entry != frequency.end(); ++entry) {
            if (entry->second <= 0) {
                continue;
            }
            auto twice = frequency.find(entry->first * 2);
            if (twice == frequency.end()) {
                continue;
            }
            int matched = std::min(entry->second, twice->second);
            pairs += matched;
            twice->second -= matched;
        }
        std::printf("%d\n", pairs);
    }
    return 0;
}
