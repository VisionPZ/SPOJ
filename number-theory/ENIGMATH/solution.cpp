#include <cstdio>

long long gcd(long long first, long long second) {
  while (second != 0) {
    long long remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long a;
    long long b;
    if (std::scanf("%lld %lld", &a, &b) != 2) return 0;
    long long divisor = gcd(a, b);
    std::printf("%lld %lld\n", b / divisor, a / divisor);
  }
  return 0;
}
