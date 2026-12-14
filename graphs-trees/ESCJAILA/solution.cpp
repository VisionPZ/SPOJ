#include <cstdio>
#include <queue>

namespace {

constexpr int MAX_DIM = 100;
constexpr int INF = 1 << 29;

char grid[MAX_DIM][MAX_DIM + 1];
int dist[MAX_DIM][MAX_DIM][2];
const int DR[4] = {-1, 1, 0, 0};
const int DC[4] = {0, 0, -1, 1};

}

int main() {
  int rows = 0;
  int columns = 0;
  while (std::scanf("%d %d", &rows, &columns) == 2 && rows != -1 && columns != -1) {
    for (int row = 0; row < rows; row++) {
      if (std::scanf("%100s", grid[row]) != 1) return 0;
    }
    int startRow = 0;
    int startColumn = 0;
    for (int row = 0; row < rows; row++) {
      for (int column = 0; column < columns; column++) {
        dist[row][column][0] = INF;
        dist[row][column][1] = INF;
        if (grid[row][column] == 'H') {
          startRow = row;
          startColumn = column;
        }
      }
    }
    std::queue<int> pending;
    dist[startRow][startColumn][0] = 0;
    pending.push((startRow * columns + startColumn) * 2);
    int answer = -1;
    while (!pending.empty()) {
      const int state = pending.front();
      pending.pop();
      const int doors = state % 2;
      const int cell = state / 2;
      const int row = cell / columns;
      const int column = cell % columns;
      const int steps = dist[row][column][doors];
      if (row == 0 || row == rows - 1 || column == 0 || column == columns - 1) {
        answer = steps + 1;
        break;
      }
      for (int direction = 0; direction < 4; direction++) {
        const int nextRow = row + DR[direction];
        const int nextColumn = column + DC[direction];
        if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) continue;
        const char target = grid[nextRow][nextColumn];
        if (target == 'W') continue;
        if (target == 'D' && doors == 0) continue;
        int nextDoors = doors;
        if (target == 'O') nextDoors = 1;
        if (target == 'C') nextDoors = 0;
        if (dist[nextRow][nextColumn][nextDoors] != INF) continue;
        dist[nextRow][nextColumn][nextDoors] = steps + 1;
        pending.push((nextRow * columns + nextColumn) * 2 + nextDoors);
      }
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
