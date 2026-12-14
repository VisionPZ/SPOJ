#include <cstdio>

int main() {
  long long n;
  while (std::scanf("%lld", &n) == 1) {
    int steps = 0;
    while (n > 0) {
      int digits[10] = {0};
      long long x = n;
      while (x > 0) {
        digits[x % 10]++;
        x /= 10;
      }
      long long m = 0;
      for (int digit = 0; digit < 10; digit++) {
        for (int repeat = 0; repeat < digits[digit]; repeat++) {
          m = m * 10 + digit;
        }
      }
      n -= m;
      steps++;
    }
    std::printf("%d\n", steps);
  }
  return 0;
}
