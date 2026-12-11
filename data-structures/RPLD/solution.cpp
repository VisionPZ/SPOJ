#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int studentCount, recordCount;
    if (std::scanf("%d %d", &studentCount, &recordCount) != 2) return 0;
    std::vector<int> keys(recordCount);
    for (int index = 0; index < recordCount; index++) {
      int student, subject;
      if (std::scanf("%d %d", &student, &subject) != 2) return 0;
      keys[index] = student * 10000 + subject;
    }
    std::sort(keys.begin(), keys.end());
    bool duplicated = false;
    for (int index = 1; index < recordCount; index++) {
      if (keys[index] == keys[index - 1]) {
        duplicated = true;
        break;
      }
    }
    std::printf("Scenario #%d: %s\n", caseIndex, duplicated ? "impossible" : "possible");
  }
  return 0;
}
