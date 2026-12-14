#include <cstdio>

int main() {
    static const int answers[17] = {
        0, 1, 1, 1, 4, 6, 19, 43, 120, 307, 866,
        2336, 6588, 18373, 52119, 147700, 422016
    };
    int tests = 0;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    for (int index = 1; index <= tests; ++index) {
        int pieces = 0;
        if (scanf("%d", &pieces) != 1) {
            return 0;
        }
        int count = (pieces >= 1 && pieces <= 16) ? answers[pieces] : 0;
        printf("Case #%d: %d\n", index, count);
    }
    return 0;
}
