#include <cmath>
#include <cstdio>

int main() {
  const long double pi = std::acos(-1.0L);
  const long double e = std::exp(1.0L);
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long n;
    if (std::scanf("%lld", &n) != 1) return 0;
    if (n <= 1) {
      std::printf("1\n");
      continue;
    }
    const long double value = n * std::log10(n / e)
        + 0.5L * std::log10(2 * pi * n) + 1.0L;
    std::printf("%lld\n", static_cast<long long>(std::floor(value)));
  }
  return 0;
}
