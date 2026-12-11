#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int rows, columns;
  static int grid[255][255];
  while (std::scanf("%d %d", &rows, &columns) == 2 && (rows != 0 || columns != 0)) {
    for (int row = 0; row < rows; row++) {
      for (int column = 0; column < columns; column++) {
        if (std::scanf("%d", &grid[row][column]) != 1) return 0;
      }
    }
    std::vector<int> sizes;
    std::vector<std::pair<int, int>> pending;
    for (int row = 0; row < rows; row++) {
      for (int column = 0; column < columns; column++) {
        if (grid[row][column] != 1) continue;
        int size = 0;
        pending.clear();
        pending.push_back({row, column});
        grid[row][column] = 0;
        while (!pending.empty()) {
          const int currentRow = pending.back().first;
          const int currentColumn = pending.back().second;
          pending.pop_back();
          size++;
          static const int dr[4] = {1, -1, 0, 0};
          static const int dc[4] = {0, 0, 1, -1};
          for (int direction = 0; direction < 4; direction++) {
            const int nextRow = currentRow + dr[direction];
            const int nextColumn = currentColumn + dc[direction];
            if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) continue;
            if (grid[nextRow][nextColumn] != 1) continue;
            grid[nextRow][nextColumn] = 0;
            pending.push_back({nextRow, nextColumn});
          }
        }
        sizes.push_back(size);
      }
    }
    std::sort(sizes.begin(), sizes.end());
    std::printf("%d\n", static_cast<int>(sizes.size()));
    for (std::size_t index = 0; index < sizes.size();) {
      std::size_t end = index;
      while (end < sizes.size() && sizes[end] == sizes[index]) end++;
      std::printf("%d %d\n", sizes[index], static_cast<int>(end - index));
      index = end;
    }
  }
  return 0;
}
