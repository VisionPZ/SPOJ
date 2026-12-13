#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long y;
    if (std::scanf("%lld", &y) != 1) return 0;
    long long disc = 1 + 8 * y;
    long long bound = 1;
    while (bound * bound <= disc) bound *= 2;
    long long low = 0;
    long long high = bound;
    while (low < high) {
      long long mid = low + (high - low + 1) / 2;
      if (mid * mid <= disc) {
        low = mid;
      } else {
        high = mid - 1;
      }
    }
    if (low * low == disc && low % 2 == 1) {
      long long n = (low - 1) / 2;
      if (n * (n + 1) / 2 == y) {
        std::printf("%lld\n", n);
        continue;
      }
    }
    std::printf("NAI\n");
  }
  return 0;
}
