#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int candies;
    if (std::scanf("%d", &candies) != 1) return 0;
    int residue = (2 * candies) % 3;
    int fives = residue == 0 ? 3 : residue;
    int sara = candies - 5 * fives;
    std::printf("Case %d: %d\n", caseIndex, sara > 0 ? sara : -1);
  }
  return 0;
}
