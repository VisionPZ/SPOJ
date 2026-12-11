#include <algorithm>
#include <climits>
#include <cstdio>

int main() {
  int n = 0;
  int m = 0;
  while (std::scanf("%d %d", &n, &m) == 2) {
    int x = 0;
    int y = 0;
    if (std::scanf("%d %d", &x, &y) != 2) return 0;
    static int power[22][22];
    for (int row = 1; row <= n; row++) {
      for (int column = 1; column <= m; column++) {
        if (std::scanf("%d", &power[row][column]) != 1) return 0;
      }
    }
    static long long best[22][22];
    const long long unreachable = LLONG_MIN / 4;
    for (int row = 0; row <= n + 1; row++) {
      for (int column = 0; column <= m + 1; column++) {
        best[row][column] = unreachable;
      }
    }
    best[x][y] = power[x][y];
    for (int row = x; row <= n; row++) {
      for (int column = y; column <= m; column++) {
        if (row == x && column == y) continue;
        const long long from =
            std::max(best[row - 1][column], best[row][column - 1]);
        if (from == unreachable) continue;
        best[row][column] = from - power[row][column];
      }
    }
    if (best[n][m] >= 0) {
      std::printf("Y %lld\n", best[n][m]);
    } else {
      std::printf("N\n");
    }
  }
  return 0;
}
