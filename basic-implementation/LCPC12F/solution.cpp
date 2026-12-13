#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  long long seenCount[2001];
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int target, cardCount;
    if (std::scanf("%d %d", &target, &cardCount) != 2) return 0;
    for (int value = 0; value <= 2000; value++) seenCount[value] = 0;
    long long pairCount = 0;
    for (int index = 0; index < cardCount; index++) {
      int card;
      if (std::scanf("%d", &card) != 1) return 0;
      int complement = target - card;
      if (complement >= 0 && complement <= 2000) pairCount += seenCount[complement];
      if (card >= 0 && card <= 2000) seenCount[card]++;
    }
    std::printf("%d. %lld\n", caseIndex, pairCount);
  }
  return 0;
}
