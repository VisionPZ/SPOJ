#include <algorithm>
#include <cstdio>

static const int infinite = 1000000000;

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static int best[101][101];
  while (caseCount--) {
    int friendCount, targetWeight;
    if (std::scanf("%d %d", &friendCount, &targetWeight) != 2) return 0;
    static int price[101];
    for (int weight = 1; weight <= targetWeight; weight++) {
      if (std::scanf("%d", &price[weight]) != 1) return 0;
    }
    for (int packets = 0; packets <= friendCount; packets++) {
      for (int weight = 0; weight <= targetWeight; weight++) best[packets][weight] = infinite;
    }
    best[0][0] = 0;
    for (int packets = 1; packets <= friendCount; packets++) {
      for (int weight = 0; weight <= targetWeight; weight++) {
        best[packets][weight] = best[packets - 1][weight];
        for (int size = 1; size <= weight; size++) {
          if (price[size] < 0 || best[packets - 1][weight - size] == infinite) continue;
          best[packets][weight] = std::min(best[packets][weight],
                                          best[packets - 1][weight - size] + price[size]);
        }
      }
    }
    std::printf("%d\n", best[friendCount][targetWeight] == infinite
                            ? -1 : best[friendCount][targetWeight]);
  }
  return 0;
}
