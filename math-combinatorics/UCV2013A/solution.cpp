#include <cstdio>

constexpr long long kMod = 1000000007LL;

long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if (exponent % 2 == 1) result = result * base % kMod;
    base = base * base % kMod;
    exponent /= 2;
  }
  return result;
}

int main() {
  long long n = 0;
  long long l = 0;
  while (std::scanf("%lld %lld", &n, &l) == 2) {
    if (n == 0 && l == 0) break;
    long long answer = 0;
    if (n == 1) {
      answer = l % kMod;
    } else {
      answer = n % kMod * ((power(n, l) - 1 + kMod) % kMod) % kMod;
      answer = answer * power(n - 1, kMod - 2) % kMod;
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
