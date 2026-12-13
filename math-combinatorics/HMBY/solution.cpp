#include <cstdio>

int main() {
  long long a, b, c, d, e, w;
  while (std::scanf("%lld %lld %lld %lld %lld %lld", &a, &b, &c, &d, &e, &w) == 6) {
    long long total = 2 * a + 4 * b + 8 * c + 16 * d + 32 * e;
    std::printf("%s\n", w % 2 == 0 && w <= total ? "YES" : "NO");
  }
  return 0;
}
