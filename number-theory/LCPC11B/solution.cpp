#include <cstdio>

using u64 = unsigned long long;
using i64 = long long;

static int distinct_primes(u64 value, u64 primes[10]) {
    int count = 0;
    for (u64 factor = 2; factor <= value / factor; ++factor) {
        if (value % factor != 0) {
            continue;
        }
        primes[count++] = factor;
        while (value % factor == 0) {
            value /= factor;
        }
    }
    if (value > 1) {
        primes[count++] = value;
    }
    return count;
}

static i64 count_coprime(u64 limit, const u64 primes[10], int primeCount) {
    i64 total = 0;
    int subsets = 1 << primeCount;
    for (int mask = 0; mask < subsets; ++mask) {
        u64 product = 1;
        int bits = 0;
        for (int index = 0; index < primeCount; ++index) {
            if (((mask >> index) & 1) == 0) {
                continue;
            }
            ++bits;
            product *= primes[index];
        }
        i64 multiples = static_cast<i64>(limit / product);
        if ((bits & 1) == 1) {
            total -= multiples;
        } else {
            total += multiples;
        }
    }
    return total;
}

int main() {
    int caseCount = 0;
    if (std::scanf("%d", &caseCount) != 1) {
        return 0;
    }
    for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
        u64 a = 0;
        u64 b = 0;
        u64 n = 0;
        if (std::scanf("%llu %llu %llu", &a, &b, &n) != 3) {
            return 0;
        }
        u64 primes[10] = {};
        int primeCount = distinct_primes(n, primes);
        i64 answer = count_coprime(b, primes, primeCount)
                     - count_coprime(a - 1, primes, primeCount);
        std::printf("Case #%d: %lld\n", caseIndex, answer);
    }
    return 0;
}
