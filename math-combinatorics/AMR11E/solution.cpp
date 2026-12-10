#include <cstdio>

static const int limit = 100000;

int main() {
  static int distinctPrimeCount[limit + 1];
  for (int prime = 2; prime <= limit; prime++) {
    if (distinctPrimeCount[prime] != 0) continue;
    for (int multiple = prime; multiple <= limit; multiple += prime) {
      distinctPrimeCount[multiple]++;
    }
  }
  static int lucky[1001];
  int found = 0;
  for (int value = 2; value <= limit && found < 1000; value++) {
    if (distinctPrimeCount[value] >= 3) lucky[++found] = value;
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int rank;
    if (std::scanf("%d", &rank) != 1) return 0;
    std::printf("%d\n", lucky[rank]);
  }
  return 0;
}
