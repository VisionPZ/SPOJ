#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long cuts;
    if (std::scanf("%lld", &cuts) != 1) return 0;
    std::printf("%lld\n", cuts * (cuts + 1) / 2 + 1);
  }
  return 0;
}
