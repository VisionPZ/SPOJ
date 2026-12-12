#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    const int NEG = -1000000;
    int n;
    while (std::scanf("%d", &n) == 1 && n != -1) {
        std::vector<int> value(n + 1, 0);
        for (int index = 1; index <= n; ++index) {
            if (std::scanf("%d", &value[index]) != 1) {
                return 0;
            }
        }
        std::vector<std::vector<int>> dp(n + 1, std::vector<int>(n + 1, NEG));
        dp[0][0] = 0;
        for (int last = 1; last <= n; ++last) {
            for (int white = 0; white < last; ++white) {
                int best = NEG;
                for (int black = 0; black < last; ++black) {
                    if (black != 0 && value[black] >= value[last]) {
                        continue;
                    }
                    best = std::max(best, dp[black][white]);
                }
                if (best != NEG) {
                    dp[last][white] = best + 1;
                }
            }
            for (int black = 0; black < last; ++black) {
                int best = NEG;
                for (int white = 0; white < last; ++white) {
                    if (white != 0 && value[white] <= value[last]) {
                        continue;
                    }
                    best = std::max(best, dp[black][white]);
                }
                if (best != NEG) {
                    dp[black][last] = best + 1;
                }
            }
        }
        int painted = 0;
        for (int black = 0; black <= n; ++black) {
            for (int white = 0; white <= n; ++white) {
                painted = std::max(painted, dp[black][white]);
            }
        }
        std::printf("%d\n", n - painted);
    }
    return 0;
}
