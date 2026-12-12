#include <cstdio>

using u64 = unsigned long long;
using i64 = long long;

static u64 gcd_u64(u64 a, u64 b) {
    while (b != 0) {
        u64 r = a % b;
        a = b;
        b = r;
    }
    return a;
}

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    while (t-- > 0) {
        u64 n = 0;
        u64 m = 0;
        u64 a = 0;
        u64 d = 0;
        if (std::scanf("%llu %llu %llu %llu", &n, &m, &a, &d) != 4) {
            return 0;
        }
        u64 divisors[5];
        for (int k = 0; k < 5; ++k) {
            divisors[k] = a + static_cast<u64>(k) * d;
        }
        i64 answer = static_cast<i64>(m - n + 1);
        for (int mask = 1; mask < 32; ++mask) {
            u64 lcm = 1;
            int bits = 0;
            bool beyond = false;
            for (int k = 0; k < 5; ++k) {
                if (((mask >> k) & 1) == 0) {
                    continue;
                }
                ++bits;
                u64 factor = divisors[k] / gcd_u64(lcm, divisors[k]);
                if (lcm > m / factor) {
                    beyond = true;
                    break;
                }
                lcm *= factor;
            }
            if (beyond) {
                continue;
            }
            u64 multiples = m / lcm - (n - 1) / lcm;
            if ((bits & 1) == 1) {
                answer -= static_cast<i64>(multiples);
            } else {
                answer += static_cast<i64>(multiples);
            }
        }
        std::printf("%lld\n", answer);
    }
    return 0;
}
