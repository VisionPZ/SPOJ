#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static char grid[25][25];
  while (caseCount--) {
    int rows, columns;
    if (std::scanf("%d %d", &rows, &columns) != 2) return 0;
    for (int row = 0; row < rows; row++) {
      if (std::scanf("%24s", grid[row]) != 1) return 0;
    }
    std::vector<std::pair<int, int>> openings;
    for (int row = 0; row < rows; row++) {
      for (int column = 0; column < columns; column++) {
        if (grid[row][column] != '.') continue;
        if (row == 0 || row == rows - 1 || column == 0 || column == columns - 1) {
          openings.push_back({row, column});
        }
      }
    }
    if (openings.size() != 2) {
      std::printf("invalid\n");
      continue;
    }
    static bool visited[25][25];
    for (int row = 0; row < rows; row++) {
      for (int column = 0; column < columns; column++) visited[row][column] = false;
    }
    std::queue<std::pair<int, int>> pending;
    pending.push(openings[0]);
    visited[openings[0].first][openings[0].second] = true;
    while (!pending.empty()) {
      const auto current = pending.front();
      pending.pop();
      static const int dr[4] = {1, -1, 0, 0};
      static const int dc[4] = {0, 0, 1, -1};
      for (int direction = 0; direction < 4; direction++) {
        const int nextRow = current.first + dr[direction];
        const int nextColumn = current.second + dc[direction];
        if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) continue;
        if (visited[nextRow][nextColumn] || grid[nextRow][nextColumn] != '.') continue;
        visited[nextRow][nextColumn] = true;
        pending.push({nextRow, nextColumn});
      }
    }
    std::printf(visited[openings[1].first][openings[1].second] ? "valid\n" : "invalid\n");
  }
  return 0;
}
