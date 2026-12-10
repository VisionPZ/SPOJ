#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    std::vector<int> first, second;
    for (int side = 0; side < 2; side++) {
      int count;
      if (std::scanf("%d", &count) != 1) return 0;
      std::vector<int> &values = side == 0 ? first : second;
      values.resize(count);
      for (int index = 0; index < count; index++) {
        if (std::scanf("%d", &values[index]) != 1) return 0;
      }
    }
    std::sort(first.begin(), first.end());
    std::sort(second.begin(), second.end());
    int firstPosition = 0;
    int secondPosition = 0;
    int best = 2000000000;
    while (firstPosition < static_cast<int>(first.size()) &&
           secondPosition < static_cast<int>(second.size())) {
      best = std::min(best, std::abs(first[firstPosition] - second[secondPosition]));
      if (first[firstPosition] < second[secondPosition]) {
        firstPosition++;
      } else {
        secondPosition++;
      }
    }
    std::printf("%d\n", best);
  }
  return 0;
}
