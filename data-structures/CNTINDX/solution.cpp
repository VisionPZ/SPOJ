#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  const int maxValue = 200000;
  int queryCount;
  while (std::scanf("%d", &queryCount) == 1) {
    std::vector<std::vector<int>> positions(maxValue + 1);
    std::vector<int> stackValues;
    if (queryCount > 0) {
      stackValues.reserve(queryCount);
    }
    for (int step = 0; step < queryCount; ++step) {
      int type;
      if (std::scanf("%d", &type) != 1) {
        return 0;
      }
      if (type == 1) {
        int value;
        if (std::scanf("%d", &value) != 1) {
          return 0;
        }
        stackValues.push_back(value);
        positions[value].push_back(static_cast<int>(stackValues.size()));
      } else if (type == 0) {
        if (stackValues.empty()) {
          std::printf("invalid\n");
        } else {
          positions[stackValues.back()].pop_back();
          stackValues.pop_back();
        }
      } else {
        int value;
        int first;
        int last;
        if (std::scanf("%d %d %d", &value, &first, &last) != 3) {
          return 0;
        }
        const std::vector<int>& occurrences = positions[value];
        std::vector<int>::const_iterator low =
            std::lower_bound(occurrences.begin(), occurrences.end(), first);
        std::vector<int>::const_iterator high =
            std::upper_bound(occurrences.begin(), occurrences.end(), last);
        std::printf("%d\n", static_cast<int>(high - low));
      }
    }
  }
  return 0;
}
