#include <algorithm>
#include <cstdio>
#include <functional>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int length, width, height, water;
    if (std::scanf("%d %d %d %d", &length, &width, &height, &water) != 4) return 0;
    int stoneCount;
    if (std::scanf("%d", &stoneCount) != 1) return 0;
    int stones[1000];
    for (int index = 0; index < stoneCount; index++) {
      if (std::scanf("%d", &stones[index]) != 1) return 0;
    }
    std::sort(stones, stones + stoneCount, std::greater<int>());
    int level = water;
    int used = 0;
    while (used < stoneCount && level <= height) {
      level += stones[used];
      used++;
    }
    std::printf("%d\n", used);
  }
  return 0;
}
