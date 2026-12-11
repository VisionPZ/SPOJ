#include <cstdio>

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    for (int tc = 1; tc <= tests; ++tc) {
        int r;
        if (scanf("%d", &r) != 1) {
            return 0;
        }
        double radius = static_cast<double>(r);
        printf("Case %d: %.2f\n", tc, 4.0 * radius * radius + 0.25);
    }
    return 0;
}
