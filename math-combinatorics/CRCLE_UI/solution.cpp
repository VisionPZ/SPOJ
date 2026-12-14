#include <cstdio>

static const long long MOD = 1000000007LL;
static const long long ORDER = MOD - 1;

static long long power_mod(long long base, long long exponent) {
    long long result = 1;
    base %= MOD;
    while (exponent > 0) {
        if (exponent & 1LL) {
            result = result * base % MOD;
        }
        base = base * base % MOD;
        exponent >>= 1;
    }
    return result;
}

static long long decimal_mod(const char *text, long long modulus) {
    long long value = 0;
    for (const char *digit = text; *digit != '\0'; ++digit) {
        value = (value * 10 + (*digit - '0')) % modulus;
    }
    return value;
}

int main() {
    int tests = 0;
    if (std::scanf("%d", &tests) != 1) {
        return 0;
    }
    char sectors[1024];
    char colors[1024];
    for (int index = 0; index < tests; ++index) {
        if (std::scanf("%1023s %1023s", sectors, colors) != 2) {
            return 0;
        }
        long long exponent = decimal_mod(sectors, ORDER);
        long long parity = decimal_mod(sectors, 2);
        long long base = (decimal_mod(colors, MOD) - 1 + MOD) % MOD;
        long long first = (base == 0) ? 0 : power_mod(base, exponent);
        long long second = (parity == 0) ? base : (MOD - base) % MOD;
        std::printf("%lld\n", (first + second) % MOD);
    }
    return 0;
}
