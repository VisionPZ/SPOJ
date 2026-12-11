#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long volume;
    if (std::scanf("%lld", &volume) != 1) return 0;
    const double side = std::cbrt(4.0 * static_cast<double>(volume));
    const double surface = std::sqrt(3.0) * side * side / 2.0
        + 4.0 * std::sqrt(3.0) * static_cast<double>(volume) / side;
    std::printf("%.10f\n", surface);
  }
  return 0;
}
