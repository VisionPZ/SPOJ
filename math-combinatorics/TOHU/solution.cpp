#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long n;
    if (std::scanf("%lld", &n) != 1) return 0;
    const double value = 0.75 - 1.0 / (2.0 * static_cast<double>(n + 1) * static_cast<double>(n + 2));
    std::printf("%.11f\n", value);
  }
  return 0;
}
