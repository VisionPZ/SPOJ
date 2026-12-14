#include <cstdio>

namespace {

const long long MOD = 1000000007LL;

long long power(long long base, long long exponent) {
  long long result = 1;
  base %= MOD;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % MOD;
    base = base * base % MOD;
    exponent >>= 1;
  }
  return result;
}

}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  const long long inverse81 = power(81, MOD - 2);
  while (testCount-- > 0) {
    long long n;
    if (std::scanf("%lld", &n) != 1) return 0;
    long long pow10 = power(10, n + 1);
    long long term = (5 * ((pow10 - 10 + MOD) % MOD) + 36 * (n % MOD)) % MOD;
    std::printf("%lld\n", term * inverse81 % MOD);
  }
  return 0;
}
