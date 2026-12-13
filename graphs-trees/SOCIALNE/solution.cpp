#include <cstdio>
#include <cstring>

int main() {
    int tests = 0;
    if (std::scanf("%d", &tests) != 1) {
        return 0;
    }
    char row[64];
    unsigned long long adjacency[50];
    for (int test = 0; test < tests; ++test) {
        if (std::scanf("%63s", row) != 1) {
            return 0;
        }
        int people = static_cast<int>(std::strlen(row));
        for (int person = 0; person < people; ++person) {
            if (person > 0 && std::scanf("%63s", row) != 1) {
                return 0;
            }
            unsigned long long mask = 0;
            for (int other = 0; other < people; ++other) {
                if (row[other] == 'Y') {
                    mask |= 1ULL << other;
                }
            }
            adjacency[person] = mask;
        }
        int bestPerson = 0;
        int bestCount = -1;
        for (int person = 0; person < people; ++person) {
            unsigned long long candidates = 0;
            for (int friendId = 0; friendId < people; ++friendId) {
                if ((adjacency[person] >> friendId) & 1ULL) {
                    candidates |= adjacency[friendId];
                }
            }
            candidates &= ~adjacency[person];
            candidates &= ~(1ULL << person);
            int possible = __builtin_popcountll(candidates);
            if (possible > bestCount) {
                bestCount = possible;
                bestPerson = person;
            }
        }
        std::printf("%d %d\n", bestPerson, bestCount);
    }
    return 0;
}
