#include <cstdio>
#include <queue>

namespace {

constexpr int kMaxSide = 500;
constexpr int kDirections = 4;

char grid[kMaxSide][kMaxSide + 1];
int distance[kMaxSide][kMaxSide];
char owner[kMaxSide][kMaxSide];
const int kRowStep[kDirections] = {-1, 1, 0, 0};
const int kColStep[kDirections] = {0, 0, -1, 1};

void solveCase(int rows, int cols) {
  std::queue<int> pending;
  for (int row = 0; row < rows; row++) {
    for (int col = 0; col < cols; col++) {
      distance[row][col] = -1;
      owner[row][col] = 0;
      char cell = grid[row][col];
      if (cell >= 'a' && cell <= 'z') {
        distance[row][col] = 0;
        owner[row][col] = cell;
        pending.push(row * cols + col);
      }
    }
  }
  while (!pending.empty()) {
    int current = pending.front();
    pending.pop();
    int row = current / cols;
    int col = current % cols;
    if (owner[row][col] == '*') continue;
    for (int direction = 0; direction < kDirections; direction++) {
      int nextRow = row + kRowStep[direction];
      int nextCol = col + kColStep[direction];
      if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols) continue;
      if (grid[nextRow][nextCol] == '#') continue;
      int nextDistance = distance[row][col] + 1;
      if (distance[nextRow][nextCol] == -1) {
        distance[nextRow][nextCol] = nextDistance;
        owner[nextRow][nextCol] = owner[row][col];
        pending.push(nextRow * cols + nextCol);
      } else if (distance[nextRow][nextCol] == nextDistance &&
                 owner[nextRow][nextCol] != owner[row][col]) {
        owner[nextRow][nextCol] = '*';
      }
    }
  }
  for (int row = 0; row < rows; row++) {
    for (int col = 0; col < cols; col++) {
      char cell = grid[row][col];
      if (cell == '#') {
        std::putchar('#');
      } else if (cell >= 'a' && cell <= 'z') {
        std::putchar(cell);
      } else if (distance[row][col] == -1) {
        std::putchar('.');
      } else {
        std::putchar(owner[row][col]);
      }
    }
    std::putchar('\n');
  }
  std::putchar('\n');
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int rows;
    int cols;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    for (int row = 0; row < rows; row++) {
      if (std::scanf("%500s", grid[row]) != 1) return 0;
    }
    solveCase(rows, cols);
  }
  return 0;
}
