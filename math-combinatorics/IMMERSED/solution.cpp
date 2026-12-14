#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long growth;
    int toxicity;
    if (std::scanf("%lld %d", &growth, &toxicity) != 2) return 0;
    const long double c = static_cast<long double>(toxicity);
    const long double target = std::logl(static_cast<long double>(growth));
    long double days = 100.0L;
    for (int step = 0; step < 12; step++) {
      const long double logDays = std::logl(days);
      const long double value = (1.0L + c * days) * logDays - target;
      const long double slope = c * logDays + (1.0L + c * days) / days;
      days -= value / slope;
    }
    std::printf("%.6Lf\n", days);
  }
  return 0;
}
