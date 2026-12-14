#include <cstdio>

static long long properDivisorSum(long long value) {
  long long total = 1;
  for (long long divisor = 2; divisor * divisor <= value; ++divisor) {
    if (value % divisor == 0) {
      total += divisor;
      if (divisor * divisor != value) total += value / divisor;
    }
  }
  return total;
}

static bool isFibonacci(long long value) {
  long long current = 0;
  long long next = 1;
  while (current < value) {
    long long following = current + next;
    current = next;
    next = following;
  }
  return current == value;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    long long value;
    long long modulus;
    if (std::scanf("%lld %lld", &value, &modulus) != 2) return 0;
    long long reduced = properDivisorSum(value) % modulus;
    long long divisorCount = 1;
    for (long long divisor = 2; divisor * divisor <= reduced; ++divisor) {
      if (reduced % divisor == 0) {
        ++divisorCount;
        if (divisor * divisor != reduced) ++divisorCount;
      }
    }
    std::printf("Case #%d : %s.\n", caseIndex, isFibonacci(divisorCount) ? "YES" : "NO");
  }
  return 0;
}
