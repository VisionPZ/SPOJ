#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int pointCount;
    if (std::scanf("%d", &pointCount) != 1) return 0;
    std::vector<int> firstSide(pointCount);
    for (int index = 0; index < pointCount; index++) {
      if (std::scanf("%d", &firstSide[index]) != 1) return 0;
    }
    std::vector<std::pair<int, int>> bridges(pointCount);
    for (int index = 0; index < pointCount; index++) {
      int secondSide;
      if (std::scanf("%d", &secondSide) != 1) return 0;
      bridges[index] = {firstSide[index], secondSide};
    }
    std::sort(bridges.begin(), bridges.end());
    std::vector<int> tails;
    for (const auto& bridge : bridges) {
      auto slot = std::upper_bound(tails.begin(), tails.end(), bridge.second);
      if (slot == tails.end()) {
        tails.push_back(bridge.second);
      } else {
        *slot = bridge.second;
      }
    }
    std::printf("%d\n", static_cast<int>(tails.size()));
  }
  return 0;
}
