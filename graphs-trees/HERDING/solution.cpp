#include <cstdio>
#include <vector>

int main() {
  int rows, columns;
  if (std::scanf("%d %d", &rows, &columns) != 2) return 0;
  static char grid[1005][1005];
  for (int row = 0; row < rows; row++) {
    if (std::scanf("%1004s", grid[row]) != 1) return 0;
  }
  const int cellCount = rows * columns;
  std::vector<char> color(cellCount, 0);
  long long cycles = 0;
  for (int start = 0; start < cellCount; start++) {
    if (color[start]) continue;
    int node = start;
    while (color[node] == 0) {
      color[node] = 1;
      const int row = node / columns;
      const int column = node % columns;
      int nextRow = row;
      int nextColumn = column;
      const char direction = grid[row][column];
      if (direction == 'N') nextRow--;
      else if (direction == 'S') nextRow++;
      else if (direction == 'E') nextColumn++;
      else nextColumn--;
      node = nextRow * columns + nextColumn;
    }
    if (color[node] == 1) cycles++;
    node = start;
    while (color[node] == 1) {
      color[node] = 2;
      const int row = node / columns;
      const int column = node % columns;
      int nextRow = row;
      int nextColumn = column;
      const char direction = grid[row][column];
      if (direction == 'N') nextRow--;
      else if (direction == 'S') nextRow++;
      else if (direction == 'E') nextColumn++;
      else nextColumn--;
      node = nextRow * columns + nextColumn;
    }
  }
  std::printf("%lld\n", cycles);
  return 0;
}
