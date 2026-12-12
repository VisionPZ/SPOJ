#include <cstdio>

int main() {
    int n;
    while (std::scanf("%d", &n) == 1 && n != 0) {
        int h[15];
        for (int i = 0; i < n; ++i) {
            if (std::scanf("%d", &h[i]) != 1) {
                return 1;
            }
        }
        for (int i = 1; i < n; ++i) {
            int key = h[i];
            int j = i - 1;
            while (j >= 0 && h[j] < key) {
                h[j + 1] = h[j];
                --j;
            }
            h[j + 1] = key;
        }
        const long long inf = 1LL << 62;
        long long penalty[16];
        long long ways[16];
        for (int s = 0; s <= n; ++s) {
            penalty[s] = inf;
            ways[s] = 0;
        }
        penalty[0] = 0;
        ways[0] = 1;
        long long sum = 0;
        for (int idx = 0; idx < n; ++idx) {
            long long x = h[idx];
            sum += x;
            long long nextPenalty[16];
            long long nextWays[16];
            for (int s = 0; s <= n; ++s) {
                nextPenalty[s] = inf;
                nextWays[s] = 0;
            }
            for (int s = 0; s <= n; ++s) {
                if (ways[s] == 0) {
                    continue;
                }
                long long count = ways[s];
                long long cost = penalty[s];
                if (cost < nextPenalty[s + 1]) {
                    nextPenalty[s + 1] = cost;
                    nextWays[s + 1] = count;
                } else if (cost == nextPenalty[s + 1]) {
                    nextWays[s + 1] += count;
                }
                if (s >= 1) {
                    long long value = cost + x;
                    long long add = count * (2LL * s);
                    if (value < nextPenalty[s]) {
                        nextPenalty[s] = value;
                        nextWays[s] = add;
                    } else if (value == nextPenalty[s]) {
                        nextWays[s] += add;
                    }
                }
                if (s >= 2) {
                    long long value = cost + 2 * x;
                    long long add = count * (1LL * s * (s - 1));
                    if (value < nextPenalty[s - 1]) {
                        nextPenalty[s - 1] = value;
                        nextWays[s - 1] = add;
                    } else if (value == nextPenalty[s - 1]) {
                        nextWays[s - 1] += add;
                    }
                }
            }
            for (int s = 0; s <= n; ++s) {
                penalty[s] = nextPenalty[s];
                ways[s] = nextWays[s];
            }
        }
        std::printf("%d %lld\n", 2 * n + 2 * (int)sum - 2 * (int)penalty[1], ways[1]);
    }
    return 0;
}
