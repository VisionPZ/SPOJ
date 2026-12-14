#include <cstdio>
typedef unsigned long long U;
int main() {
  int t;
  if (scanf("%d", &t) - 1) return 0;
  while (t--) {
    U n;
    if (scanf("%llu", &n) - 1) return 0;
    U q = 14 * n * n + 9 * n + 2;
    printf("%llu\n", n / 4 * q + n % 4 * q / 4);
  }
  return 0;
}
