#include <algorithm>
#include <cstdio>
#include <cstring>

int main() {
  int instanceCount;
  if (std::scanf("%d", &instanceCount) != 1) return 0;
  static int best[1001];
  while (instanceCount--) {
    int capacity, bagCount;
    if (std::scanf("%d %d", &capacity, &bagCount) != 2) return 0;
    std::memset(best, 0, sizeof(best));
    for (int bag = 0; bag < bagCount; bag++) {
      int weight, value;
      if (std::scanf("%d %d", &weight, &value) != 2) return 0;
      for (int capacityLeft = capacity; capacityLeft >= weight; capacityLeft--) {
        best[capacityLeft] = std::max(best[capacityLeft],
                                     best[capacityLeft - weight] + value);
      }
    }
    std::printf("Hey stupid robber, you can get %d.\n", best[capacity]);
  }
  return 0;
}
