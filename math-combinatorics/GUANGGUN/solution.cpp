#include <cstdio>

int main() {
  unsigned long long n;
  while (std::scanf("%llu", &n) == 1) {
    if (n <= 9) {
      std::printf("%llu\n", n * n);
      continue;
    }
    const unsigned long long quotient = (n - 9) / 9;
    const unsigned long long remainder = (n - 9) % 9;
    std::printf("%llu\n", 81 * (quotient + 1) + remainder * remainder);
  }
  return 0;
}
