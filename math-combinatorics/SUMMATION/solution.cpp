#include <cstdio>

namespace {

constexpr long long kMod = 100000007;

long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % kMod;
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    long long total = 0;
    for (int index = 0; index < elementCount; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      total += value;
    }
    long long answer = total % kMod * power(2, elementCount - 1) % kMod;
    std::printf("Case %d: %lld\n", caseIndex, answer);
  }
  return 0;
}
