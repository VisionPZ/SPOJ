#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long first, second, third;
    if (std::scanf("%lld %lld %lld", &first, &second, &third) != 3) return 0;
    std::printf("%lld\n", first * first - 2 * second);
  }
  return 0;
}
