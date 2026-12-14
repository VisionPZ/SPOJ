#include <cstdio>
#include <vector>

static long long modPow(long long base, long long exponent, long long modulus) {
  long long result = 1 % modulus;
  base %= modulus;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % modulus;
    base = base * base % modulus;
    exponent >>= 1;
  }
  return result;
}

int main() {
  long long prime;
  int candidateCount;
  while (std::scanf("%lld %d", &prime, &candidateCount) == 2) {
    if (prime == 0 && candidateCount == 0) break;
    std::vector<long long> primeFactors;
    long long remaining = prime - 1;
    for (long long divisor = 2; divisor * divisor <= remaining; ++divisor) {
      if (remaining % divisor == 0) {
        primeFactors.push_back(divisor);
        while (remaining % divisor == 0) remaining /= divisor;
      }
    }
    if (remaining > 1) primeFactors.push_back(remaining);
    for (int index = 0; index < candidateCount; ++index) {
      long long candidate;
      if (std::scanf("%lld", &candidate) != 1) return 0;
      candidate %= prime;
      bool primitive = candidate != 0;
      for (long long factor : primeFactors) {
        if (primitive && modPow(candidate, (prime - 1) / factor, prime) == 1) {
          primitive = false;
        }
      }
      std::printf("%s\n", primitive ? "YES" : "NO");
    }
  }
  return 0;
}
