#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    long long total = 0;
    long long best = 0;
    long long current = 0;
    for (int i = 0; i < n; i++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      total += value;
      current += value;
      if (current > best) best = current;
      if (current < 0) current = 0;
    }
    std::printf("%lld\n", 2 * best - total);
  }
  return 0;
}
