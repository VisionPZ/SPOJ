#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    long long running = 0;
    long long lowest = 0;
    for (int index = 0; index < elementCount; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      running += value;
      if (running < lowest) lowest = running;
    }
    std::printf("Scenario #%d: %lld\n", caseIndex, 1 - lowest);
  }
  return 0;
}
