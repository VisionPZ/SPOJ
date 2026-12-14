#include <cstdio>

namespace {

const int kMaxSide = 200;
const int kMaxRows = kMaxSide + 2;
const int kMaxCells = kMaxRows * kMaxRows;
const int kUnreachable = 1 << 29;

char grid[kMaxRows][kMaxRows];
int distanceTo[3][kMaxCells];
int queueCells[kMaxCells];

void search(int rowCount, int columnCount, int source, int house) {
  int cellCount = rowCount * columnCount;
  for (int cell = 0; cell < cellCount; cell++) distanceTo[house][cell] = kUnreachable;
  distanceTo[house][source] = 0;
  int head = 0;
  int tail = 1;
  queueCells[0] = source;
  const int rowStep[4] = {1, -1, 0, 0};
  const int columnStep[4] = {0, 0, 1, -1};
  while (head < tail) {
    int cell = queueCells[head++];
    int row = cell / columnCount;
    int column = cell % columnCount;
    for (int direction = 0; direction < 4; direction++) {
      int nextRow = row + rowStep[direction];
      int nextColumn = column + columnStep[direction];
      if (nextRow < 0 || nextRow >= rowCount || nextColumn < 0 || nextColumn >= columnCount) continue;
      if (grid[nextRow][nextColumn] == '#') continue;
      int nextCell = nextRow * columnCount + nextColumn;
      if (distanceTo[house][nextCell] != kUnreachable) continue;
      distanceTo[house][nextCell] = distanceTo[house][cell] + 1;
      queueCells[tail++] = nextCell;
    }
  }
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int rowCount = 0;
    int columnCount = 0;
    if (std::scanf("%d %d", &rowCount, &columnCount) != 2) return 0;
    int rows = rowCount + 2;
    int columns = columnCount + 2;
    for (int row = 0; row < rows; row++)
      for (int column = 0; column < columns; column++) grid[row][column] = '.';
    int source[3] = {-1, -1, -1};
    char line[kMaxRows];
    for (int row = 0; row < rowCount; row++) {
      if (std::scanf("%200s", line) != 1) return 0;
      for (int column = 0; column < columnCount; column++) {
        char cell = line[column];
        grid[row + 1][column + 1] = cell;
        if (cell == '1') source[0] = (row + 1) * columns + column + 1;
        if (cell == '2') source[1] = (row + 1) * columns + column + 1;
        if (cell == '3') source[2] = (row + 1) * columns + column + 1;
      }
    }
    for (int house = 0; house < 3; house++) search(rows, columns, source[house], house);
    int best = kUnreachable;
    for (int cell = 0; cell < rows * columns; cell++) {
      int row = cell / columns;
      int column = cell % columns;
      if (grid[row][column] == '#') continue;
      int meeting = 0;
      for (int house = 0; house < 3; house++)
        if (distanceTo[house][cell] > meeting) meeting = distanceTo[house][cell];
      if (meeting < best) best = meeting;
    }
    std::printf("%d\n", best);
  }
  return 0;
}
