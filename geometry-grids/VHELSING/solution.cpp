#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  const double volumeFactor = 8.0 * (2.0 - std::sqrt(2.0));
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int radius;
    if (std::scanf("%d", &radius) != 1) return 0;
    const double volume = volumeFactor * radius * radius * radius;
    std::printf("%.4f\n", volume);
  }
  return 0;
}
