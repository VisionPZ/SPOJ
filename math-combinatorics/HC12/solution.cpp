#include <algorithm>
#include <cstdio>
#include <vector>

static const long long MOD = 1000000007;
static const int MAX_N = 10000;

static long long powMod(long long base, long long exponent) {
  long long result = 1;
  base %= MOD;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % MOD;
    base = base * base % MOD;
    exponent >>= 1;
  }
  return result;
}

int main() {
  std::vector<long long> factorial(MAX_N + 1);
  std::vector<long long> inverseFactorial(MAX_N + 1);
  factorial[0] = 1;
  for (int value = 1; value <= MAX_N; value++) {
    factorial[value] = factorial[value - 1] * value % MOD;
  }
  inverseFactorial[MAX_N] = powMod(factorial[MAX_N], MOD - 2);
  for (int value = MAX_N; value > 0; value--) {
    inverseFactorial[value - 1] = inverseFactorial[value] * value % MOD;
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<long long> numbers;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int count, hand;
    if (std::scanf("%d %d", &count, &hand) != 2) return 0;
    numbers.resize(count);
    for (int index = 0; index < count; index++) {
      if (std::scanf("%lld", &numbers[index]) != 1) return 0;
    }
    std::sort(numbers.begin(), numbers.end());
    long long total = 0;
    for (int index = hand - 1; index < count; index++) {
      long long ways = factorial[index] * inverseFactorial[hand - 1] % MOD *
                       inverseFactorial[index - (hand - 1)] % MOD;
      total = (total + numbers[index] % MOD * ways) % MOD;
    }
    std::printf("Case #%d: %lld\n", caseIndex, total);
  }
  return 0;
}
