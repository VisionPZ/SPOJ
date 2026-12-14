#include <cstdio>

namespace {

constexpr int maxSide = 100;

char predatorOf(char cell) {
  if (cell == 'W') return 'G';
  if (cell == 'A') return 'W';
  return 'A';
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static char predatorTable[256];
  for (int code = 0; code < 256; code++) {
    predatorTable[code] = predatorOf(static_cast<char>(code));
  }
  static char grid[maxSide + 2][maxSide + 2];
  static char nextGrid[maxSide + 2][maxSide + 2];
  static char rowBuffer[maxSide + 1];
  while (caseCount-- > 0) {
    int rowCount;
    int columnCount;
    int dayCount;
    if (std::scanf("%d %d %d", &rowCount, &columnCount, &dayCount) != 3) return 0;
    for (int row = 0; row < rowCount; row++) {
      if (columnCount > 0 && std::scanf("%100s", rowBuffer) != 1) return 0;
      for (int column = 0; column < columnCount; column++) {
        grid[row + 1][column + 1] = rowBuffer[column];
      }
    }
    for (int column = 0; column <= columnCount + 1; column++) {
      grid[0][column] = '.';
      grid[rowCount + 1][column] = '.';
      nextGrid[0][column] = '.';
      nextGrid[rowCount + 1][column] = '.';
    }
    for (int row = 0; row <= rowCount + 1; row++) {
      grid[row][0] = '.';
      grid[row][columnCount + 1] = '.';
      nextGrid[row][0] = '.';
      nextGrid[row][columnCount + 1] = '.';
    }
    char (*current)[maxSide + 2] = grid;
    char (*next)[maxSide + 2] = nextGrid;
    for (int day = 0; day < dayCount; day++) {
      bool changed = false;
      for (int row = 1; row <= rowCount; row++) {
        for (int column = 1; column <= columnCount; column++) {
          char cell = current[row][column];
          char predator = predatorTable[static_cast<unsigned char>(cell)];
          bool beaten = (current[row - 1][column] == predator) |
                        (current[row + 1][column] == predator) |
                        (current[row][column - 1] == predator) |
                        (current[row][column + 1] == predator);
          char updated = beaten ? predator : cell;
          next[row][column] = updated;
          changed = changed | (updated != cell);
        }
      }
      char (*swap)[maxSide + 2] = current;
      current = next;
      next = swap;
      if (!changed) break;
    }
    for (int row = 1; row <= rowCount; row++) {
      std::fwrite(&current[row][1], 1, columnCount, stdout);
      std::putchar('\n');
    }
  }
  return 0;
}
