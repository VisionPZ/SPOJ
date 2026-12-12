#include <cstdio>

constexpr unsigned long long MOD = 1000000007ULL;

struct FibPair {
  unsigned long long current;
  unsigned long long next;
};

FibPair fibonacci(unsigned long long index) {
  if (index == 0) return {0ULL, 1ULL};
  FibPair half = fibonacci(index >> 1);
  unsigned long long a = half.current;
  unsigned long long b = half.next;
  unsigned long long even = a * ((2ULL * b + MOD - a) % MOD) % MOD;
  unsigned long long odd = (a * a % MOD + b * b % MOD) % MOD;
  if (index & 1ULL) return {odd, (even + odd) % MOD};
  return {even, odd};
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    unsigned long long n;
    if (std::scanf("%llu", &n) != 1) return 0;
    if (n < 2) {
      std::printf("%llu\n", 2ULL * n);
    } else {
      std::printf("%llu\n", fibonacci(n + 3ULL).current);
    }
  }
  return 0;
}
