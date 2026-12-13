#include <cstdio>

namespace {
constexpr int LIMIT = 100000;

int isqrt(long long x) {
    int lo = 0;
    int hi = LIMIT;
    while (lo < hi) {
        int mid = (lo + hi + 1) / 2;
        if (static_cast<long long>(mid) * mid <= x) {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    return lo;
}
}

int main() {
    static bool composite[LIMIT + 1];
    static int prime_count[LIMIT + 1];
    for (int i = 2; i <= LIMIT; ++i) {
        if (!composite[i]) {
            for (int j = i + i; j <= LIMIT; j += i) {
                composite[j] = true;
            }
        }
    }
    for (int i = 1; i <= LIMIT; ++i) {
        prime_count[i] = prime_count[i - 1];
        if (i >= 2 && !composite[i]) {
            ++prime_count[i];
        }
    }
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 1;
    }
    while (t-- > 0) {
        long long n = 0;
        long long k = 0;
        if (std::scanf("%lld %lld", &n, &k) != 2) {
            return 1;
        }
        int upper = isqrt(n);
        int lower = isqrt(k);
        if (lower > upper) {
            lower = upper;
        }
        std::printf("%d %d\n", prime_count[upper], prime_count[upper] - prime_count[lower]);
    }
    return 0;
}
