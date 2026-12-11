#include <algorithm>
#include <cstdio>

int main() {
  const long long infinite = 1000000000000000000LL;
  int caseNumber = 0;
  while (true) {
    int rowCount;
    if (std::scanf("%d", &rowCount) != 1 || rowCount == 0) break;
    long long previous[3] = {infinite, infinite, infinite};
    for (int row = 0; row < rowCount; row++) {
      long long cost[3];
      if (std::scanf("%lld %lld %lld", &cost[0], &cost[1], &cost[2]) != 3) return 0;
      if (row == 0) {
        previous[0] = infinite;
        previous[1] = cost[1];
        previous[2] = cost[1] + cost[2];
        continue;
      }
      long long current[3];
      current[0] = std::min(previous[0], previous[1]) + cost[0];
      current[1] = std::min(std::min(previous[0], previous[1]),
                           std::min(previous[2], current[0])) + cost[1];
      current[2] = std::min(std::min(previous[1], previous[2]), current[1]) + cost[2];
      for (int column = 0; column < 3; column++) previous[column] = current[column];
    }
    std::printf("%d. %lld\n", ++caseNumber, previous[1]);
  }
  return 0;
}
