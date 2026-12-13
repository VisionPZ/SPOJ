#include <cstdio>

static long long fibonacci(long long index, long long modulus) {
  long long current = 0;
  long long next = 1 % modulus;
  for (int bit = 62; bit >= 0; --bit) {
    long long doubled = current * ((2 * next - current + modulus) % modulus) % modulus;
    long long shifted = (current * current + next * next) % modulus;
    if ((index >> bit) & 1) {
      current = shifted;
      next = (doubled + shifted) % modulus;
    } else {
      current = doubled;
      next = shifted;
    }
  }
  return current;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long n;
    long long modulus;
    if (std::scanf("%lld %lld", &n, &modulus) != 2) return 0;
    long long term = fibonacci(n + 2, modulus);
    long long result = (2 * term - n % modulus - 2) % modulus;
    if (result < 0) result += modulus;
    std::printf("%lld\n", result);
  }
  return 0;
}
