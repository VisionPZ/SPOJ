#include <cstdio>

static unsigned long long gcd(unsigned long long a, unsigned long long b) {
  while (b != 0) {
    unsigned long long remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}

int main() {
  unsigned long long first = 0;
  unsigned long long second = 0;
  unsigned long long third = 0;
  while (std::scanf("%llu %llu %llu", &first, &second, &third) == 3) {
    std::printf("%llu\n", gcd(gcd(first, second), third));
  }
  return 0;
}
