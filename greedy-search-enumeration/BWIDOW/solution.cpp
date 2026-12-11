#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int ringCount;
    if (std::scanf("%d", &ringCount) != 1) return 0;
    std::vector<int> inner(ringCount);
    std::vector<int> outer(ringCount);
    for (int index = 0; index < ringCount; index++) {
      if (std::scanf("%d %d", &inner[index], &outer[index]) != 2) return 0;
    }
    int largestInner = -1;
    int candidate = -1;
    int occurrences = 0;
    for (int index = 0; index < ringCount; index++) {
      if (inner[index] > largestInner) {
        largestInner = inner[index];
        candidate = index;
        occurrences = 1;
      } else if (inner[index] == largestInner) {
        occurrences++;
      }
    }
    bool possible = occurrences == 1;
    if (possible) {
      for (int index = 0; index < ringCount; index++) {
        if (index != candidate && outer[index] >= largestInner) {
          possible = false;
          break;
        }
      }
    }
    std::printf("%d\n", possible ? candidate + 1 : -1);
  }
  return 0;
}
