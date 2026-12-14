#include <cstdio>

static int gcd(int a, int b) {
  while (b != 0) {
    int remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}

int main() {
  int m, n;
  while (std::scanf("%d %d", &m, &n) == 2) {
    if (m == 0 && n == 0) break;
    int g = gcd(m, n);
    long long ways = 4LL * (m / g + n / g - 2);
    std::printf("%lld\n", ways);
  }
  return 0;
}
