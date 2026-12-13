#include <algorithm>
#include <cstdio>
#include <functional>
#include <vector>

int main() {
  int paperCount;
  while (std::scanf("%d", &paperCount) == 1 && paperCount != 0) {
    std::vector<int> citations(paperCount);
    bool complete = true;
    for (int index = 0; index < paperCount; index++) {
      if (std::scanf("%d", &citations[index]) != 1) {
        complete = false;
        break;
      }
    }
    if (!complete) return 0;
    std::sort(citations.begin(), citations.end(), std::greater<int>());
    int hIndex = 0;
    while (hIndex < paperCount && citations[hIndex] >= hIndex + 1) hIndex++;
    std::printf("%d\n", hIndex);
  }
  return 0;
}
