#include <cstdio>

int main() {
    const char position[5] = {'W', 'A', 'A', 'M', 'W'};
    const char direction[5] = {'L', 'L', 'R', 'R', 'R'};
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        long long n = 0;
        if (std::scanf("%lld", &n) != 1) {
            break;
        }
        if (n == 1) {
            std::printf("poor conductor\n");
            continue;
        }
        const long long index = n - 2;
        const long long row = index / 5 + 1;
        const int slot = static_cast<int>(index % 5);
        const int physical = (row % 2 == 1) ? slot : 4 - slot;
        std::printf("%lld %c %c\n", row, position[physical], direction[physical]);
    }
    return 0;
}
