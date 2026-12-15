#include <cstdio>

constexpr long long kMod = 1000000007LL;
constexpr int kMaxFactorial = 2000;

long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if (exponent & 1) {
      result = result * base % kMod;
    }
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}

int main() {
  long long factorial[kMaxFactorial + 1];
  long long inverseFactorial[kMaxFactorial + 1];
  factorial[0] = 1;
  for (int index = 1; index <= kMaxFactorial; index++) {
    factorial[index] = factorial[index - 1] * index % kMod;
  }
  inverseFactorial[kMaxFactorial] = power(factorial[kMaxFactorial], kMod - 2);
  for (int index = kMaxFactorial; index > 0; index--) {
    inverseFactorial[index - 1] = inverseFactorial[index] * index % kMod;
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int typeCount;
    if (std::scanf("%d", &typeCount) != 1) return 0;
    int totalPairs = 0;
    long long denominator = 1;
    for (int index = 0; index < typeCount; index++) {
      int pairs;
      if (std::scanf("%d", &pairs) != 1) return 0;
      totalPairs += pairs;
      denominator = denominator * inverseFactorial[pairs] % kMod;
    }
    long long answer = factorial[2 * totalPairs] * inverseFactorial[totalPairs + 1] % kMod;
    answer = answer * denominator % kMod;
    std::printf("%lld\n", answer);
  }
  return 0;
}
