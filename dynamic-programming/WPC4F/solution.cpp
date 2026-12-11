#include <algorithm>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int rowCount;
    if (std::scanf("%d", &rowCount) != 1) return 0;
    const int kInfinity = 1000000000;
    int dp[3] = {0, 0, 0};
    bool firstRow = true;
    for (int row = 0; row < rowCount; row++) {
      int cost[3];
      if (std::scanf("%d %d %d", &cost[0], &cost[1], &cost[2]) != 3) return 0;
      if (firstRow) {
        for (int column = 0; column < 3; column++) dp[column] = cost[column];
        firstRow = false;
      } else {
        int next[3];
        for (int column = 0; column < 3; column++) {
          int best = kInfinity;
          for (int previous = 0; previous < 3; previous++) {
            if (previous != column) best = std::min(best, dp[previous]);
          }
          next[column] = best + cost[column];
        }
        for (int column = 0; column < 3; column++) dp[column] = next[column];
      }
    }
    int answer = 0;
    if (!firstRow) answer = std::min(dp[0], std::min(dp[1], dp[2]));
    std::printf("%d\n", answer);
  }
  return 0;
}
