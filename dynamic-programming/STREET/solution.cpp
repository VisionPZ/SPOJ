#include <algorithm>
#include <cstdio>

int main() {
  int n, k, t;
  while (std::scanf("%d %d %d", &n, &k, &t) == 3) {
    static int r[505];
    for (int i = 0; i < n; i++) {
      if (std::scanf("%d", &r[i]) != 1) return 0;
    }
    static int prev[505], cur[505];
    for (int i = 0; i <= n; i++) prev[i] = 0;
    for (int b = 0; b < k; b++) {
      cur[0] = 0;
      for (int i = 1; i <= n; i++) {
        int best = cur[i - 1];
        int lowest = 101;
        int limit = std::min(t, i);
        for (int len = 1; len <= limit; len++) {
          lowest = std::min(lowest, r[i - len]);
          int candidate = prev[i - len] + lowest * len;
          if (candidate > best) best = candidate;
        }
        cur[i] = best;
      }
      bool unchanged = true;
      for (int i = 0; i <= n; i++) {
        if (cur[i] != prev[i]) unchanged = false;
        prev[i] = cur[i];
      }
      if (unchanged) break;
    }
    std::printf("%d\n", prev[n]);
  }
  return 0;
}
