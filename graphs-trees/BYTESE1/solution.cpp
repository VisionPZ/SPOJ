#include <climits>
#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  const int maxCells = 100 * 100;
  std::vector<int> guardTimes(maxCells);
  std::vector<int> distances(maxCells);
  while (caseCount-- > 0) {
    int rows;
    int cols;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    const int cellCount = rows * cols;
    for (int index = 0; index < cellCount; index++) {
      if (std::scanf("%d", &guardTimes[index]) != 1) return 0;
    }
    int targetRow;
    int targetCol;
    long long bombTime;
    if (std::scanf("%d %d %lld", &targetRow, &targetCol, &bombTime) != 3) return 0;
    const int targetIndex = (targetRow - 1) * cols + (targetCol - 1);
    for (int index = 0; index < cellCount; index++) distances[index] = INT_MAX;
    using Entry = std::pair<int, int>;
    std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> pending;
    distances[0] = guardTimes[0];
    pending.push(Entry(guardTimes[0], 0));
    while (!pending.empty()) {
      const Entry current = pending.top();
      pending.pop();
      const int arrivalTime = current.first;
      const int cellIndex = current.second;
      if (arrivalTime != distances[cellIndex]) continue;
      if (cellIndex == targetIndex) break;
      const int row = cellIndex / cols;
      const int col = cellIndex % cols;
      const int nextRows[4] = {row - 1, row + 1, row, row};
      const int nextCols[4] = {col, col, col - 1, col + 1};
      for (int direction = 0; direction < 4; direction++) {
        const int nextRow = nextRows[direction];
        const int nextCol = nextCols[direction];
        if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols) continue;
        const int nextIndex = nextRow * cols + nextCol;
        const int nextTime = arrivalTime + guardTimes[nextIndex];
        if (nextTime < distances[nextIndex]) {
          distances[nextIndex] = nextTime;
          pending.push(Entry(nextTime, nextIndex));
        }
      }
    }
    if (static_cast<long long>(distances[targetIndex]) <= bombTime) {
      std::printf("YES\n%lld\n", bombTime - distances[targetIndex]);
    } else {
      std::printf("NO\n");
    }
  }
  return 0;
}
