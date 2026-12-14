#include <cstdio>

namespace {

const long long MOD = 1000000007LL;

void fibonacciPair(unsigned long long index, long long &current, long long &next) {
  if (index == 0) {
    current = 0;
    next = 1;
    return;
  }
  long long half, halfNext;
  fibonacciPair(index >> 1, half, halfNext);
  long long even = half * ((2 * halfNext % MOD) - half + MOD) % MOD;
  long long odd = (half * half % MOD + halfNext * halfNext % MOD) % MOD;
  if (index & 1ULL) {
    current = odd;
    next = (even + odd) % MOD;
  } else {
    current = even;
    next = odd;
  }
}

}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  for (int test = 0; test < testCount; test++) {
    unsigned long long n;
    if (std::scanf("%llu", &n) != 1) return 0;
    long long first, second;
    fibonacciPair(n + 1, first, second);
    std::printf("$%lld\n", (first * second % MOD - 1 + MOD) % MOD);
  }
  return 0;
}
