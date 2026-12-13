#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int width;
    int height;
    if (std::scanf("%d %d", &width, &height) != 2) return 0;
    std::vector<std::string> grid(height);
    char line[128];
    for (int row = 0; row < height; row++) {
      if (std::scanf("%127s", line) != 1) return 0;
      grid[row] = line;
    }
    std::vector<std::vector<int>> current(height, std::vector<int>(height, -1));
    std::vector<std::vector<int>> following(height, std::vector<int>(height, -1));
    current[0][0] = grid[0][0] == '*' ? 1 : 0;
    const int stepCount = height + width - 2;
    for (int step = 1; step <= stepCount; step++) {
      for (std::vector<int>& values : following) {
        std::fill(values.begin(), values.end(), -1);
      }
      const int lowest = std::max(0, step - (width - 1));
      const int highest = std::min(height - 1, step);
      for (int first = lowest; first <= highest; first++) {
        const int firstColumn = step - first;
        if (grid[first][firstColumn] == '#') continue;
        const int firstGain = grid[first][firstColumn] == '*' ? 1 : 0;
        const std::vector<int>& currentRow = current[first];
        const std::vector<int>* previousRow = first > 0 ? &current[first - 1] : nullptr;
        for (int second = lowest; second <= highest; second++) {
          if (grid[second][step - second] == '#') continue;
          int best = currentRow[second];
          if (second > 0 && currentRow[second - 1] > best) best = currentRow[second - 1];
          if (previousRow != nullptr) {
            if ((*previousRow)[second] > best) best = (*previousRow)[second];
            if (second > 0 && (*previousRow)[second - 1] > best) best = (*previousRow)[second - 1];
          }
          if (best < 0) continue;
          int gain = firstGain;
          if (second != first && grid[second][step - second] == '*') gain++;
          following[first][second] = best + gain;
        }
      }
      current.swap(following);
    }
    std::printf("%d\n", current[height - 1][height - 1]);
  }
  return 0;
}
