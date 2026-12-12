#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int stationCount;
    if (std::scanf("%d", &stationCount) != 1) return 0;
    long long distance[50][50] = {};
    for (int from = 0; from < stationCount; from++) {
      for (int to = 0; to < stationCount; to++) {
        if (std::scanf("%lld", &distance[from][to]) != 1) return 0;
      }
    }
    for (int middle = 0; middle < stationCount; middle++) {
      for (int from = 0; from < stationCount; from++) {
        for (int to = 0; to < stationCount; to++) {
          long long candidate = distance[from][middle] + distance[middle][to];
          if (candidate < distance[from][to]) {
            distance[from][to] = candidate;
          }
        }
      }
    }
    int orderCount;
    if (std::scanf("%d", &orderCount) != 1) return 0;
    long long total = 0;
    for (int order = 0; order < orderCount; order++) {
      int source;
      int destination;
      if (std::scanf("%d %d", &source, &destination) != 2) return 0;
      total += distance[source - 1][destination - 1];
    }
    std::printf("Case #%d: %lld\n", caseIndex, total);
  }
  return 0;
}
