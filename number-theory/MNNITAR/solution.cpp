#include <cstdio>

namespace {

const long long MOD = 1000000007LL;
const long long EXP_MOD = MOD - 1;

long long mulmod(long long a, long long b, long long m) {
  return static_cast<long long>(static_cast<__int128>(a) * b % m);
}

void fibPair(long long n, long long m, long long &value, long long &next) {
  if (n == 0) {
    value = 0;
    next = 1 % m;
    return;
  }
  long long half, halfNext;
  fibPair(n >> 1, m, half, halfNext);
  long long even = mulmod(half, (2 * halfNext % m - half + m) % m, m);
  long long odd = (mulmod(half, half, m) + mulmod(halfNext, halfNext, m)) % m;
  if (n & 1) {
    value = odd;
    next = (even + odd) % m;
  } else {
    value = even;
    next = odd;
  }
}

long long powmod(long long base, long long exponent, long long m) {
  long long result = 1 % m;
  base %= m;
  while (exponent > 0) {
    if (exponent & 1) result = mulmod(result, base, m);
    base = mulmod(base, base, m);
    exponent >>= 1;
  }
  return result;
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long n;
    if (std::scanf("%lld", &n) != 1) return 0;
    long long fibonacci, next;
    fibPair(n, EXP_MOD, fibonacci, next);
    std::printf("%lld\n", powmod(2, fibonacci, MOD));
  }
  return 0;
}
