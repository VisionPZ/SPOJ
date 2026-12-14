#include <cstdio>

long long gcd(long long a, long long b) {
  while (b != 0) {
    long long remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long m;
    long long n;
    if (std::scanf("%lld %lld", &m, &n) != 2) return 0;
    long long g = gcd(m, n);
    long long u = m / g;
    long long v = n / g;
    long long uv = u * v;
    long long w = 1;
    long long rest = g;
    while (true) {
      long long e = gcd(rest, uv);
      if (e == 1) break;
      w *= e;
      rest /= e;
    }
    std::printf("%lld\n", u * v * w);
  }
  return 0;
}
