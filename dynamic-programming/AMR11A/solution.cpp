#include <cstdio>

static const int maxSide = 505;
static int grid[maxSide][maxSide];
static long long need[maxSide][maxSide];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int rows, columns;
    if (std::scanf("%d %d", &rows, &columns) != 2) return 0;
    for (int row = 1; row <= rows; row++) {
      for (int column = 1; column <= columns; column++) {
        if (std::scanf("%d", &grid[row][column]) != 1) return 0;
      }
    }
    need[rows][columns] = 1 - grid[rows][columns];
    if (need[rows][columns] < 1) need[rows][columns] = 1;
    for (int column = columns - 1; column >= 1; column--) {
      need[rows][column] = need[rows][column + 1] - grid[rows][column];
      if (need[rows][column] < 1) need[rows][column] = 1;
    }
    for (int row = rows - 1; row >= 1; row--) {
      need[row][columns] = need[row + 1][columns] - grid[row][columns];
      if (need[row][columns] < 1) need[row][columns] = 1;
    }
    for (int row = rows - 1; row >= 1; row--) {
      for (int column = columns - 1; column >= 1; column--) {
        const long long following = need[row + 1][column] < need[row][column + 1]
            ? need[row + 1][column] : need[row][column + 1];
        need[row][column] = following - grid[row][column];
        if (need[row][column] < 1) need[row][column] = 1;
      }
    }
    std::printf("%lld\n", need[1][1]);
  }
  return 0;
}
