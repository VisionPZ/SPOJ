#include <cstdio>

int main() {
    unsigned long long dp[64][64] = {};
    dp[0][0] = 1;
    for (int n = 1; n <= 63; ++n) {
        unsigned long long next[64][64] = {};
        for (int longest = 0; longest < n; ++longest) {
            for (int run = 0; run <= longest; ++run) {
                unsigned long long count = dp[longest][run];
                if (count == 0) {
                    continue;
                }
                next[longest][0] += count;
                int grown = run + 1;
                int reached = grown > longest ? grown : longest;
                next[reached][grown] += count;
            }
        }
        for (int longest = 0; longest <= n; ++longest) {
            unsigned long long total = 0;
            for (int run = 0; run <= longest; ++run) {
                total += next[longest][run];
            }
            std::printf(longest == 0 ? "%llu" : " %llu", total);
        }
        std::printf("\n");
        for (int longest = 0; longest <= n; ++longest) {
            for (int run = 0; run <= n; ++run) {
                dp[longest][run] = next[longest][run];
            }
        }
    }
    return 0;
}
