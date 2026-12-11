#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long white, black;
    if (std::scanf("%lld %lld", &white, &black) != 2) return 0;
    std::printf("%.6f\n", (black % 2) ? 1.0 : 0.0);
  }
  return 0;
}
