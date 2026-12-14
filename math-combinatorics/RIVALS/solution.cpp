#include <cstdio>
#include <vector>

static const long long MOD = 1000000007LL;

static long long modpow(long long base, long long exp) {
    long long result = 1;
    base %= MOD;
    while (exp > 0) {
        if (exp & 1) result = result * base % MOD;
        base = base * base % MOD;
        exp >>= 1;
    }
    return result;
}

int main() {
    int t = 0;
    if (scanf("%d", &t) != 1) return 0;
    if (t < 1) return 0;
    std::vector<int> xs(static_cast<size_t>(t));
    std::vector<int> ys(static_cast<size_t>(t));
    int limit = 0;
    for (int i = 0; i < t; ++i) {
        if (scanf("%d %d", &xs[i], &ys[i]) != 2) return 0;
        int sum = xs[i] + ys[i];
        if (sum > limit) limit = sum;
    }
    std::vector<long long> fact(static_cast<size_t>(limit) + 1);
    std::vector<long long> inv_fact(static_cast<size_t>(limit) + 1);
    fact[0] = 1;
    for (int i = 1; i <= limit; ++i) fact[i] = fact[i - 1] * i % MOD;
    inv_fact[limit] = modpow(fact[limit], MOD - 2);
    for (int i = limit; i >= 1; --i) inv_fact[i - 1] = inv_fact[i] * i % MOD;
    for (int i = 0; i < t; ++i) {
        int n = xs[i] + ys[i];
        long long answer = fact[n] * inv_fact[xs[i]] % MOD * inv_fact[ys[i]] % MOD;
        printf("%lld\n", answer);
    }
    return 0;
}
