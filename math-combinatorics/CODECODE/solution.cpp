#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int coderPercent;
    int accuracyPercent;
    if (std::scanf("%d %d", &coderPercent, &accuracyPercent) != 2) return 0;
    int weight = coderPercent * accuracyPercent +
                 (100 - coderPercent) * (100 - accuracyPercent);
    std::printf("%d.%02d%%\n", weight / 100, weight % 100);
  }
  return 0;
}
