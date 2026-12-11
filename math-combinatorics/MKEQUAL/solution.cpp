#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    long long total = 0;
    for (int index = 0; index < elementCount; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      total += value;
    }
    std::printf("%d\n", total % elementCount == 0 ? elementCount : elementCount - 1);
  }
  return 0;
}
