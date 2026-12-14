#include <cstdio>

int main() {
    int testCount = 0;
    if (std::scanf("%d", &testCount) != 1) {
        return 0;
    }
    for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
        long long turns = 0;
        if (std::scanf("%lld", &turns) != 1) {
            return 0;
        }
        long long blocks = turns / 4;
        int remainder = static_cast<int>(turns % 4);
        long long x = -2 * blocks;
        long long y = -2 * blocks;
        if (remainder >= 1) {
            x += 4 * blocks + 1;
        }
        if (remainder >= 2) {
            y += 4 * blocks + 2;
        }
        if (remainder >= 3) {
            x -= 4 * blocks + 3;
        }
        std::printf("%lld %lld\n", x, y);
    }
    return 0;
}
