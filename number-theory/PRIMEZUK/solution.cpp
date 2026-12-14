#include <cstdio>

unsigned long long largestPrimeFactor(unsigned long long value) {
  unsigned long long largest = 1;
  if (value % 2 == 0) {
    largest = 2;
    while (value % 2 == 0) value /= 2;
  }
  for (unsigned long long divisor = 3; divisor * divisor <= value; divisor += 2) {
    if (value % divisor == 0) {
      largest = divisor;
      while (value % divisor == 0) value /= divisor;
    }
  }
  if (value > 1) largest = value;
  return largest;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int primeCount;
    if (std::scanf("%d", &primeCount) != 1) return 0;
    unsigned long long product = 1;
    for (int index = 0; index < primeCount; index++) {
      unsigned long long prime;
      if (std::scanf("%llu", &prime) != 1) return 0;
      product *= prime;
    }
    std::printf("Case #%d: %llu\n", caseIndex, largestPrimeFactor(product + 1));
  }
  return 0;
}
