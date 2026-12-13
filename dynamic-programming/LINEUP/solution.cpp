#include <algorithm>
#include <cstdio>

int main() {
    int cases;
    if (scanf("%d", &cases) != 1) return 0;
    while (cases-- > 0) {
        int strength[11][11];
        for (int player = 0; player < 11; ++player) {
            for (int position = 0; position < 11; ++position) {
                if (scanf("%d", &strength[player][position]) != 1) return 0;
            }
        }
        int dp[1 << 11];
        std::fill(dp, dp + (1 << 11), -1);
        dp[0] = 0;
        for (int mask = 0; mask < (1 << 11); ++mask) {
            if (dp[mask] < 0) continue;
            int player = __builtin_popcount(static_cast<unsigned>(mask));
            if (player == 11) continue;
            for (int position = 0; position < 11; ++position) {
                if (strength[player][position] == 0) continue;
                if (mask & (1 << position)) continue;
                int next = mask | (1 << position);
                int total = dp[mask] + strength[player][position];
                if (total > dp[next]) dp[next] = total;
            }
        }
        printf("%d\n", dp[(1 << 11) - 1]);
    }
    return 0;
}
