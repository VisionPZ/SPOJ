#include <cstdio>

constexpr int kModulus = 314159;
constexpr int kHalf = (kModulus + 1) / 2;

int modularPower(int base, int exponent) {
  long long result = 1;
  long long factor = base;
  while (exponent > 0) {
    if ((exponent & 1) != 0) {
      result = result * factor % kModulus;
    }
    factor = factor * factor % kModulus;
    exponent >>= 1;
  }
  return static_cast<int>(result);
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; ++index) {
    int length;
    if (std::scanf("%d", &length) != 1) return 0;
    long long evenZeroes = modularPower(10, length) + modularPower(8, length);
    evenZeroes %= kModulus;
    std::printf("%lld\n", evenZeroes * kHalf % kModulus);
  }
  return 0;
}
