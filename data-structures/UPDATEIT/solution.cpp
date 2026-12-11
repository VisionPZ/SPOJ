#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int elementCount, updateCount;
    if (std::scanf("%d %d", &elementCount, &updateCount) != 2) return 0;
    std::vector<long long> difference(elementCount + 1, 0);
    for (int index = 0; index < updateCount; index++) {
      int first, second, value;
      if (std::scanf("%d %d %d", &first, &second, &value) != 3) return 0;
      difference[first] += value;
      if (second + 1 < elementCount) difference[second + 1] -= value;
    }
    std::vector<long long> values(elementCount);
    long long running = 0;
    for (int index = 0; index < elementCount; index++) {
      running += difference[index];
      values[index] = running;
    }
    int queryCount;
    if (std::scanf("%d", &queryCount) != 1) return 0;
    for (int index = 0; index < queryCount; index++) {
      int query;
      if (std::scanf("%d", &query) != 1) return 0;
      std::printf("%lld\n", values[query]);
    }
  }
  return 0;
}
