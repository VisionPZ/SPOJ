#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int chickCount, needed, barn;
    long long timeLimit;
    if (std::scanf("%d %d %d %lld", &chickCount, &needed, &barn, &timeLimit) != 4) return 0;
    std::vector<long long> positions(chickCount);
    std::vector<long long> speeds(chickCount);
    for (int index = 0; index < chickCount; index++) {
      if (std::scanf("%lld", &positions[index]) != 1) return 0;
    }
    for (int index = 0; index < chickCount; index++) {
      if (std::scanf("%lld", &speeds[index]) != 1) return 0;
    }
    long long swaps = 0;
    int reached = 0;
    int blocking = 0;
    for (int index = chickCount - 1; index >= 0 && reached < needed; index--) {
      if (barn - positions[index] <= speeds[index] * timeLimit) {
        reached++;
        swaps += blocking;
      } else {
        blocking++;
      }
    }
    if (reached < needed) {
      std::printf("Case #%d: IMPOSSIBLE\n", caseIndex);
    } else {
      std::printf("Case #%d: %lld\n", caseIndex, swaps);
    }
  }
  return 0;
}
