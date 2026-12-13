#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int levelCount;
    if (std::scanf("%d", &levelCount) != 1) return 0;
    long long runningLife = 0;
    long long lowestPrefix = 0;
    for (int index = 0; index < levelCount; index++) {
      long long change;
      if (std::scanf("%lld", &change) != 1) return 0;
      runningLife += change;
      if (index == 0 || runningLife < lowestPrefix) lowestPrefix = runningLife;
    }
    long long answer = 1 - lowestPrefix;
    if (answer < 0) answer = 0;
    std::printf("%lld\n", answer);
  }
  return 0;
}
