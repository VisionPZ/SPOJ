#include <cstdio>

const long long MOD = 1000000007LL;

long long power(long long base, long long exponent, long long modulus) {
  base %= modulus;
  long long result = 1;
  while (exponent > 0) {
    if ((exponent & 1LL) != 0LL) {
      result = result * base % modulus;
    }
    base = base * base % modulus;
    exponent >>= 1;
  }
  return result;
}

int main() {
  long long a = 0;
  long long b = 0;
  long long c = 0;
  while (scanf("%lld %lld %lld", &a, &b, &c) == 3) {
    if (a == -1 && b == -1 && c == -1) {
      break;
    }
    long long answer = 0;
    if (b == 0 && c > 0) {
      answer = 1;
    } else {
      long long reduced = a % MOD;
      if (reduced == 0) {
        answer = 0;
      } else {
        long long exponent = power(b, c, MOD - 1);
        answer = power(reduced, exponent, MOD);
      }
    }
    printf("%lld\n", answer);
  }
  return 0;
}
