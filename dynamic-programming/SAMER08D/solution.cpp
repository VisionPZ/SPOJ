#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>

int main() {
    const int max_len = 1000;
    static char first[max_len + 1];
    static char second[max_len + 1];
    std::vector<int> dp((max_len + 1) * (max_len + 1));
    std::vector<int> match((max_len + 1) * (max_len + 1));
    int k = 0;
    while (std::scanf("%d", &k) == 1 && k != 0) {
        if (std::scanf("%1000s", first) != 1 || std::scanf("%1000s", second) != 1) {
            break;
        }
        const int n = static_cast<int>(std::strlen(first));
        const int m = static_cast<int>(std::strlen(second));
        const int width = m + 1;
        std::fill(dp.begin(), dp.begin() + (n + 1) * width, 0);
        std::fill(match.begin(), match.begin() + (n + 1) * width, 0);
        for (int i = 1; i <= n; ++i) {
            for (int j = 1; j <= m; ++j) {
                const int index = i * width + j;
                const int diagonal = (i - 1) * width + (j - 1);
                if (first[i - 1] == second[j - 1]) {
                    match[index] = match[diagonal] + 1;
                } else {
                    match[index] = 0;
                }
                int best = std::max(dp[(i - 1) * width + j], dp[i * width + (j - 1)]);
                if (match[index] >= k) {
                    best = std::max(best, dp[(i - k) * width + (j - k)] + k);
                    if (match[index] > k) {
                        best = std::max(best, dp[diagonal] + 1);
                    }
                }
                dp[index] = best;
            }
        }
        std::printf("%d\n", dp[n * width + m]);
    }
    return 0;
}
