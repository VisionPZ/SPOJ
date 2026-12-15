#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
    for (int i = 0; i < t; ++i) {
        unsigned long long n, m;
        if (scanf("%llu %llu", &n, &m) != 2) return 0;
        unsigned long long best = ~0ULL;
        for (int b = 0; b <= 60; ++b) {
            if ((m >> b) & 1ULL) continue;
            unsigned long long low = (b == 0) ? 0ULL : ((1ULL << b) - 1ULL);
            unsigned long long high = m & ~((1ULL << (b + 1)) - 1ULL);
            unsigned long long x = high | (1ULL << b) | (n & low);
            unsigned long long k = x ^ n;
            if (k < best) best = k;
        }
        printf("%llu\n", best);
    }
    return 0;
}
