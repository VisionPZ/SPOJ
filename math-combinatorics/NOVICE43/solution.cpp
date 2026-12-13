#include <cstdint>
#include <cstdio>

int main() {
    constexpr int max_n = 25;
    unsigned long long stir[max_n + 1][max_n + 1] = {};
    stir[0][0] = 1;
    for (int n = 1; n <= max_n; ++n) {
        for (int k = 1; k <= n; ++k) {
            stir[n][k] = stir[n - 1][k - 1] +
                         static_cast<unsigned long long>(k) * stir[n - 1][k];
        }
    }
    unsigned long long bell[max_n + 1] = {};
    for (int n = 0; n <= max_n; ++n) {
        for (int k = 0; k <= n; ++k) {
            bell[n] += stir[n][k];
        }
    }
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    for (int i = 0; i < tests; ++i) {
        int n;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        if (n < 0 || n > max_n) {
            printf("0\n");
        } else {
            printf("%llu\n", bell[n]);
        }
    }
    return 0;
}
