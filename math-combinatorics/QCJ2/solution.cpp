#include <cstdio>

int main() {
  const long long mod = 761238923;
  long long catalan[101];
  for (int n = 1; n <= 100; n++) {
    long long answer = 1;
    for (int p = 2; p <= 2 * n; p++) {
      bool prime = true;
      for (int d = 2; d * d <= p; d++) {
        if (p % d == 0) {
          prime = false;
          break;
        }
      }
      if (!prime) continue;
      int exponent = 0;
      for (long long power = p; power <= 2 * n; power *= p) {
        exponent += (int)(2 * n / power) - 2 * (int)(n / power);
      }
      int rest = n + 1;
      while (rest % p == 0) {
        exponent--;
        rest /= p;
      }
      for (int i = 0; i < exponent; i++) answer = answer * p % mod;
    }
    catalan[n] = answer;
  }
  int n;
  while (std::scanf("%d", &n) == 1 && n != 0) {
    std::printf("%lld\n", catalan[n]);
  }
  return 0;
}
