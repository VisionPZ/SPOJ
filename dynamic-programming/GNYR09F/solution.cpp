#include <cstdio>

static unsigned long long table[101][101][2];

int main() {
  table[1][0][0] = 1;
  table[1][0][1] = 1;
  for (int length = 2; length <= 100; length++) {
    for (int pairs = 0; pairs < length; pairs++) {
      for (int last = 0; last <= 1; last++) {
        const unsigned long long ways = table[length - 1][pairs][last];
        if (!ways) continue;
        table[length][pairs][0] += ways;
        table[length][pairs + last][1] += ways;
      }
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int identifier, length, pairs;
    if (std::scanf("%d %d %d", &identifier, &length, &pairs) != 3) return 0;
    std::printf("%d %llu\n", identifier, table[length][pairs][0] + table[length][pairs][1]);
  }
  return 0;
}
