#include <cstdio>
#include <queue>
#include <vector>

int main() {
  int rows, cols;
  if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
  int cellCount = rows * cols;
  std::vector<int> grid(cellCount);
  for (int index = 0; index < cellCount; index++) {
    char digit;
    if (std::scanf(" %c", &digit) != 1) return 0;
    grid[index] = digit - '0';
  }
  std::vector<int> distance(cellCount, -1);
  std::queue<int> pending;
  distance[0] = 0;
  pending.push(0);
  while (!pending.empty()) {
    int cell = pending.front();
    pending.pop();
    int row = cell / cols;
    int col = cell % cols;
    int step = grid[cell];
    if (step == 0) continue;
    int nextRow[4] = {row - step, row + step, row, row};
    int nextCol[4] = {col, col, col - step, col + step};
    for (int direction = 0; direction < 4; direction++) {
      if (nextRow[direction] < 0 || nextRow[direction] >= rows) continue;
      if (nextCol[direction] < 0 || nextCol[direction] >= cols) continue;
      int next = nextRow[direction] * cols + nextCol[direction];
      if (distance[next] == -1) {
        distance[next] = distance[cell] + 1;
        pending.push(next);
      }
    }
  }
  std::printf("%d\n", distance[cellCount - 1]);
  return 0;
}
