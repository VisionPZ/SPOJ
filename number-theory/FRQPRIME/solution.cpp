#include <cstdio>

int main() {
  static bool composite[100001];
  static int primeCount[100001];
  composite[0] = true;
  composite[1] = true;
  for (int value = 2; value <= 100000; value++) {
    if (!composite[value]) {
      for (long long multiple = (long long)value * value; multiple <= 100000; multiple += value) {
        composite[multiple] = true;
      }
    }
  }
  for (int value = 1; value <= 100000; value++) {
    primeCount[value] = primeCount[value - 1] + (composite[value] ? 0 : 1);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int limit;
    int needed;
    if (std::scanf("%d %d", &limit, &needed) != 2) return 0;
    long long answer = 0;
    if (needed == 0) {
      answer = (long long)(limit - 1) * limit / 2;
    } else if (needed <= primeCount[limit]) {
      int high = 2;
      for (int low = 2; low <= limit; low++) {
        if (high < low) high = low;
        while (high <= limit && primeCount[high] - primeCount[low - 1] < needed) high++;
        if (high > limit) break;
        answer += limit - high + 1;
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
