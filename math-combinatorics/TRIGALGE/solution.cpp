#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    double a, b, c;
    if (std::scanf("%lf %lf %lf", &a, &b, &c) != 3) return 0;
    double low = -100002.0;
    double high = 100002.0;
    for (int step = 0; step < 60; step++) {
      double mid = (low + high) / 2.0;
      if (a * mid + b * std::sin(mid) < c) {
        low = mid;
      } else {
        high = mid;
      }
    }
    double x = (low + high) / 2.0;
    if (std::fabs(x) < 5e-7) x = 0.0;
    std::printf("%.6f\n", x);
  }
  return 0;
}
