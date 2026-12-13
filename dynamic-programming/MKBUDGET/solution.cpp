#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseNumber = 0;
  while (true) {
    int months = 0;
    if (std::scanf("%d", &months) != 1) break;
    if (months == 0) break;
    long long hireCost = 0;
    long long salary = 0;
    long long severance = 0;
    if (std::scanf("%lld %lld %lld", &hireCost, &salary, &severance) != 3) return 0;
    std::vector<long long> need(months);
    for (int index = 0; index < months; index++) {
      if (std::scanf("%lld", &need[index]) != 1) return 0;
    }
    std::vector<long long> levels(need);
    levels.push_back(0);
    std::sort(levels.begin(), levels.end());
    levels.erase(std::unique(levels.begin(), levels.end()), levels.end());
    const long long INF = 4000000000000000000LL;
    const int levelCount = static_cast<int>(levels.size());
    std::vector<long long> dp(levelCount, INF);
    std::vector<long long> next(levelCount, INF);
    dp[0] = 0;
    for (int month = 0; month < months; month++) {
      for (int target = 0; target < levelCount; target++) {
        next[target] = INF;
        if (levels[target] < need[month]) continue;
        for (int source = 0; source < levelCount; source++) {
          if (dp[source] >= INF) continue;
          long long change = 0;
          if (levels[target] > levels[source]) {
            change = hireCost * (levels[target] - levels[source]);
          } else {
            change = severance * (levels[source] - levels[target]);
          }
          const long long candidate = dp[source] + salary * levels[target] + change;
          if (candidate < next[target]) next[target] = candidate;
        }
      }
      dp.swap(next);
    }
    long long best = INF;
    for (int target = 0; target < levelCount; target++) {
      if (dp[target] < best) best = dp[target];
    }
    caseNumber++;
    std::printf("Case %d, cost = $%lld\n", caseNumber, best);
  }
  return 0;
}
