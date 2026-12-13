#include <cstdio>

int main() {
  int primes[7000];
  int primeCount = 0;
  bool composite[65537] = {};
  for (int value = 2; value <= 65536; value++) {
    if (!composite[value]) {
      primes[primeCount++] = value;
      for (long long multiple = 1LL * value * value; multiple <= 65536; multiple += value) {
        composite[multiple] = true;
      }
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    unsigned long long limit;
    if (std::scanf("%llu", &limit) != 1) return 0;
    unsigned long long candidate = limit - 1;
    if (candidate > 2 && candidate % 2 == 0) candidate--;
    while (candidate > 2) {
      bool isPrime = true;
      for (int index = 0; index < primeCount; index++) {
        long long divisor = primes[index];
        if (divisor * divisor > (long long)candidate) break;
        if (candidate % divisor == 0) {
          isPrime = false;
          break;
        }
      }
      if (isPrime) break;
      candidate -= 2;
    }
    std::printf("%llu\n", candidate);
  }
  return 0;
}
