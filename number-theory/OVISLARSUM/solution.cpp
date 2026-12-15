#include <cstdio>

static const unsigned long long MOD = 1000000007ULL;
static const unsigned long long INVERSE_TWO = 500000004ULL;

static unsigned long long multiply(unsigned long long left, unsigned long long right) {
  return left * right % MOD;
}

static unsigned long long prefixSum(unsigned long long limit, unsigned long long modulus) {
  unsigned long long blocks = limit / modulus;
  unsigned long long remainder = limit % modulus;
  unsigned long long fullBlock =
      multiply(multiply(modulus % MOD, (modulus - 1) % MOD), INVERSE_TWO);
  unsigned long long partial =
      multiply(multiply(remainder % MOD, (remainder + 1) % MOD), INVERSE_TWO);
  return (multiply(blocks % MOD, fullBlock) + partial) % MOD;
}

int main() {
  unsigned long long left, right, modulus;
  while (std::scanf("%llu %llu %llu", &left, &right, &modulus) == 3) {
    unsigned long long total =
        (prefixSum(right, modulus) + MOD - prefixSum(left - 1, modulus)) % MOD;
    std::printf("%llu\n", total);
  }
  return 0;
}
