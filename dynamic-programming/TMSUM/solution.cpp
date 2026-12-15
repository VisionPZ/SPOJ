#include <algorithm>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    long long values[100];
    for (int index = 0; index < elementCount; index++) {
      if (std::scanf("%lld", &values[index]) != 1) return 0;
    }
    std::sort(values, values + elementCount);
    long long best[100];
    best[0] = values[0];
    for (int index = 1; index < elementCount; index++) {
      long long single = best[index - 1] + values[index];
      long long pair = values[index - 1] * values[index];
      if (index >= 2) pair += best[index - 2];
      best[index] = std::max(single, pair);
    }
    std::printf("%lld\n", best[elementCount - 1]);
  }
  return 0;
}
