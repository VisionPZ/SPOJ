#include <cstdio>

constexpr int limit = 1000000;
int smallestPrimeFactor[limit + 1];

void buildSieve() {
  for (int value = 2; value <= limit; value++) smallestPrimeFactor[value] = value;
  for (int prime = 2; prime * prime <= limit; prime++) {
    if (smallestPrimeFactor[prime] != prime) continue;
    for (int multiple = prime * prime; multiple <= limit; multiple += prime) {
      if (smallestPrimeFactor[multiple] == multiple) smallestPrimeFactor[multiple] = prime;
    }
  }
}

int maxExponent(int value) {
  int best = 0;
  while (value > 1) {
    int prime = smallestPrimeFactor[value];
    int exponent = 0;
    while (value % prime == 0) {
      value /= prime;
      exponent++;
    }
    if (exponent > best) best = exponent;
  }
  return best;
}

int main() {
  buildSieve();
  int caseCount = 0;
  if (scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    int value = 0;
    if (scanf("%d", &value) != 1) return 0;
    printf("%d\n", maxExponent(value));
  }
  return 0;
}
