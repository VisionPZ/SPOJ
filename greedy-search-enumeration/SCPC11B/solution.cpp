#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int stationCount;
  while (std::scanf("%d", &stationCount) == 1 && stationCount != 0) {
    std::vector<int> positions;
    positions.push_back(0);
    for (int index = 0; index < stationCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      positions.push_back(value);
    }
    std::sort(positions.begin(), positions.end());
    bool possible = true;
    for (std::size_t index = 1; index < positions.size(); index++) {
      if (positions[index] - positions[index - 1] > 200) {
        possible = false;
        break;
      }
    }
    if (2 * (1422 - positions.back()) > 200) possible = false;
    std::printf("%s\n", possible ? "POSSIBLE" : "IMPOSSIBLE");
  }
  return 0;
}
