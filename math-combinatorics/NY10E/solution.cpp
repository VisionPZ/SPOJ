#include <cstdio>

int main() {
  static unsigned long long ways[65];
  ways[0] = 1;
  for (int digit = 0; digit <= 9; digit++) {
    for (int length = 1; length <= 64; length++) {
      ways[length] += ways[length - 1];
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int identifier, length;
    if (std::scanf("%d %d", &identifier, &length) != 2) return 0;
    std::printf("%d %llu\n", identifier, ways[length]);
  }
  return 0;
}
