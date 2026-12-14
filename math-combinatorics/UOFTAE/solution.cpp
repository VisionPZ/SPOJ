#include <cstdio>
#include <cstring>

namespace {
const long long MOD = 1000000007LL;
}

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    long long ways[201];
    long long prefix[202];
    for (int scenario = 0; scenario < t; ++scenario) {
        int n = 0;
        int m = 0;
        if (std::scanf("%d %d", &n, &m) != 2) {
            return 0;
        }
        std::memset(ways, 0, sizeof(ways));
        ways[0] = 1;
        for (int fox = 0; fox < n; ++fox) {
            int low = 0;
            int high = 0;
            if (std::scanf("%d %d", &low, &high) != 2) {
                return 0;
            }
            prefix[0] = 0;
            for (int sum = 0; sum <= m; ++sum) {
                prefix[sum + 1] = (prefix[sum] + ways[sum]) % MOD;
            }
            for (int sum = 0; sum <= m; ++sum) {
                int from = sum - high;
                int to = sum - low;
                long long result = 0;
                if (to >= 0) {
                    if (from < 0) {
                        from = 0;
                    }
                    result = (prefix[to + 1] - prefix[from] + MOD) % MOD;
                }
                ways[sum] = result;
            }
        }
        std::printf("%lld\n", ways[m]);
    }
    return 0;
}
