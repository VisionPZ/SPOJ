#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    long long hx, hy, kx, ky;
    if (std::scanf("%lld %lld %lld %lld", &hx, &hy, &kx, &ky) != 4) return 0;
    double sx = static_cast<double>(hx + kx);
    double sy = static_cast<double>(hy + ky);
    std::printf("Case %d: %.6f\n", index, std::sqrt(sx * sx + sy * sy));
  }
  return 0;
}
