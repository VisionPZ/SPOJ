#include <cstdio>

constexpr unsigned long long MODULUS = 1000000007ULL;

unsigned long long modularPower(unsigned long long base, unsigned long long exponent) {
  unsigned long long result = 1;
  base %= MODULUS;
  while (exponent > 0) {
    if ((exponent & 1ULL) != 0ULL) {
      result = result * base % MODULUS;
    }
    base = base * base % MODULUS;
    exponent >>= 1;
  }
  return result;
}

int main() {
  const unsigned long long inverseThree = modularPower(3, MODULUS - 2);
  unsigned long long length;
  while (std::scanf("%llu", &length) == 1) {
    const unsigned long long powerOfTwo = modularPower(2, length);
    const unsigned long long addend = (length % 2 == 0) ? 2 : 1;
    const unsigned long long numerator = (powerOfTwo + addend) % MODULUS;
    std::printf("%llu\n", numerator * inverseThree % MODULUS);
  }
  return 0;
}
