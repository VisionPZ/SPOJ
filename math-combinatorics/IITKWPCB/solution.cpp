#include <cstdio>
#include <numeric>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
    long long candidate = value / 2;
    while (std::gcd(candidate, value) != 1) candidate--;
    std::printf("%lld\n", candidate);
  }
  return 0;
}
