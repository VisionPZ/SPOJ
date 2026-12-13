#include <cstdio>

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) {
    return 1;
  }
  constexpr long long modulus = 1000000007LL;
  for (int test = 0; test < caseCount; ++test) {
    long long n = 0;
    if (std::scanf("%lld", &n) != 1) {
      return 1;
    }
    long long exponent = n - 1;
    long long base = 2;
    long long answer = 1;
    while (exponent > 0) {
      if ((exponent & 1) != 0) {
        answer = answer * base % modulus;
      }
      base = base * base % modulus;
      exponent >>= 1;
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
