#include <cstdio>
#include <deque>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static char grid[1005][1005];
  static int distance[1005][1005];
  static const int dr[4] = {1, -1, 0, 0};
  static const int dc[4] = {0, 0, 1, -1};
  while (caseCount--) {
    int rows, columns;
    if (std::scanf("%d %d", &rows, &columns) != 2) return 0;
    for (int row = 0; row < rows; row++) {
      if (std::scanf("%1004s", grid[row]) != 1) return 0;
    }
    for (int row = 0; row < rows; row++) {
      for (int column = 0; column < columns; column++) distance[row][column] = -1;
    }
    std::deque<std::pair<int, int>> pending;
    distance[0][0] = 0;
    pending.push_back({0, 0});
    while (!pending.empty()) {
      const std::pair<int, int> current = pending.front();
      pending.pop_front();
      const int row = current.first;
      const int column = current.second;
      for (int direction = 0; direction < 4; direction++) {
        const int nextRow = row + dr[direction];
        const int nextColumn = column + dc[direction];
        if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) continue;
        const int cost = grid[nextRow][nextColumn] != grid[row][column] ? 1 : 0;
        const int candidate = distance[row][column] + cost;
        if (distance[nextRow][nextColumn] != -1 && distance[nextRow][nextColumn] <= candidate) continue;
        distance[nextRow][nextColumn] = candidate;
        if (cost == 0) {
          pending.push_front({nextRow, nextColumn});
        } else {
          pending.push_back({nextRow, nextColumn});
        }
      }
    }
    std::printf("%d\n", distance[rows - 1][columns - 1]);
  }
  return 0;
}
