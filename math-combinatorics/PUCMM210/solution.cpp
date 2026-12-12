#include <cstdio>
#include <vector>

int main() {
    const long long mod = 1000000003LL;
    const int limit = 1000000;
    std::vector<long long> prefix(static_cast<size_t>(limit) + 1, 0);
    for (int k = 1; k <= limit; ++k) {
        long long triangular = static_cast<long long>(k) * (k + 1) / 2;
        long long term = triangular % mod * (triangular % mod) % mod;
        prefix[k] = (prefix[k - 1] + term) % mod;
    }
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        int n = 0;
        if (std::scanf("%d", &n) != 1) {
            return 0;
        }
        std::printf("%lld\n", prefix[n]);
    }
    return 0;
}
