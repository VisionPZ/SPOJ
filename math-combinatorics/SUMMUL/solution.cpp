#include <cstdio>

static const long long MOD = 1000000007LL;

static void fibonacci(long long n, long long &current, long long &next) {
    if (n == 0) {
        current = 0;
        next = 1;
        return;
    }
    long long a;
    long long b;
    fibonacci(n >> 1, a, b);
    long long even = a * ((2 * b % MOD - a + MOD) % MOD) % MOD;
    long long odd = (a * a % MOD + b * b % MOD) % MOD;
    if (n & 1) {
        current = odd;
        next = (even + odd) % MOD;
    } else {
        current = even;
        next = odd;
    }
}

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    while (tests-- > 0) {
        long long n;
        if (scanf("%lld", &n) != 1) {
            return 0;
        }
        long long value;
        long long following;
        fibonacci(2 * n, value, following);
        printf("%lld\n", (value - n % MOD + MOD) % MOD);
    }
    return 0;
}
