#include <cstdio>

static const char *const segmentList[10] = {
    "abcdef", "bc", "abdeg", "abcdg", "bcfg",
    "acdfg", "acdefg", "abc", "abcdefg", "abcdfg"};

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int digit;
    if (std::scanf("%d", &digit) != 1) return 0;
    std::printf("Case %d: %s\n", caseIndex, segmentList[digit]);
  }
  return 0;
}
