#include <cstdio>
#include <cstdlib>
#include <numeric>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long first, second;
    if (std::scanf("%lld %lld", &first, &second) != 2) return 0;
    const long long difference = std::llabs(first - second);
    const long long common = std::gcd(std::llabs(first), std::llabs(second));
    std::printf("%lld\n", difference / common);
  }
  return 0;
}
