#include <cstdio>

constexpr int limit = 1000000;
bool happy[limit];
bool composite[limit];

void buildSieve() {
  for (int value = 2; value < limit; value++) {
    if (composite[value]) continue;
    if (value % 4 == 1) {
      for (int multiple = value; multiple < limit; multiple += value) happy[multiple] = true;
    }
    for (long long multiple = 1LL * value * value; multiple < limit; multiple += value) {
      composite[multiple] = true;
    }
  }
}

int main() {
  buildSieve();
  int caseCount = 0;
  if (scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    int side = 0;
    if (scanf("%d", &side) != 1) return 0;
    bool possible = side >= 2 && side < limit && happy[side];
    printf("%s\n", possible ? "YES" : "NO");
  }
  return 0;
}
