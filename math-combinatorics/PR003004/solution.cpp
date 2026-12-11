#include <cstdio>

static long long digitSumUpTo(long long value) {
  if (value <= 0) return 0;
  long long total = 0;
  long long factor = 1;
  while (factor <= value) {
    const long long higher = value / (factor * 10);
    const long long current = (value / factor) % 10;
    const long long lower = value % factor;
    total += higher * 45 * factor;
    total += current * (current - 1) / 2 * factor;
    total += current * (lower + 1);
    factor *= 10;
  }
  return total;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long first, second;
    if (std::scanf("%lld %lld", &first, &second) != 2) return 0;
    std::printf("%lld\n", digitSumUpTo(second) - digitSumUpTo(first - 1));
  }
  return 0;
}
