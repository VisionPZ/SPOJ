#include <cstdio>

static const long long kMod = 1000000007LL;

static long long Power(long long base, long long exponent) {
    long long result = 1;
    base %= kMod;
    while (exponent > 0) {
        if ((exponent & 1) != 0) {
            result = result * base % kMod;
        }
        base = base * base % kMod;
        exponent >>= 1;
    }
    return result;
}

int main() {
    int testCount = 0;
    if (std::scanf("%d", &testCount) != 1) {
        return 1;
    }
    for (int test = 0; test < testCount; ++test) {
        int low = 0;
        int high = 0;
        int exponent = 0;
        if (std::scanf("%d %d %d", &low, &high, &exponent) != 3) {
            return 1;
        }
        long long answer = 0;
        for (int divisor = 1; divisor <= high; ++divisor) {
            const long long multiples = high / divisor - (low - 1) / divisor;
            const long long term = Power(divisor, exponent);
            answer = (answer + term * multiples) % kMod;
        }
        std::printf("%lld\n", answer);
    }
    return 0;
}
