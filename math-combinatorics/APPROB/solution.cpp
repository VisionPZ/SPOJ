#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    if (n % 2 == 0) {
      std::printf("1/%d\n", 4 * n);
    } else {
      long long numerator = (3LL * n * n + 1) / 4;
      long long denominator = 3LL * n * n * n;
      std::printf("%lld/%lld\n", numerator, denominator);
    }
  }
  return 0;
}
