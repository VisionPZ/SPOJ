#include <cstdio>
#include <vector>

int main() {
    const long long MOD = 1000000007LL;
    int t;
    if (std::scanf("%d", &t) != 1) return 0;
    std::vector<int> ns(t);
    int maxN = 2;
    for (int i = 0; i < t; ++i) {
        if (std::scanf("%d", &ns[i]) != 1) return 0;
        if (ns[i] > maxN) maxN = ns[i];
    }
    std::vector<long long> pow2(maxN + 1);
    pow2[0] = 1;
    for (int i = 1; i <= maxN; ++i) pow2[i] = pow2[i - 1] * 2 % MOD;
    for (int i = 0; i < t; ++i) {
        int n = ns[i];
        long long ans = 1;
        if (n >= 2) ans = static_cast<long long>(n + 1) * pow2[n - 2] % MOD;
        std::printf("Case %d: %lld\n", i + 1, ans);
    }
    return 0;
}
