#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static char grid[105][105];
  static int distance[105][105];
  static int queueRow[105 * 105];
  static int queueCol[105 * 105];
  while (caseCount-- > 0) {
    int rows, cols;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    int startRow = -1, startCol = -1, goalRow = -1, goalCol = -1;
    for (int row = 0; row < rows; row++) {
      char line[128];
      if (std::scanf("%127s", line) != 1) return 0;
      for (int col = 0; col < cols; col++) {
        char cell = line[col];
        grid[row][col] = cell;
        distance[row][col] = -1;
        if (cell == '$') {
          startRow = row;
          startCol = col;
        } else if (cell == '#') {
          goalRow = row;
          goalCol = col;
        }
      }
    }
    int head = 0, tail = 0;
    if (startRow >= 0) {
      distance[startRow][startCol] = 0;
      queueRow[tail] = startRow;
      queueCol[tail] = startCol;
      tail++;
    }
    while (head < tail) {
      int row = queueRow[head];
      int col = queueCol[head];
      head++;
      if (row == goalRow && col == goalCol) break;
      int base = distance[row][col];
      const int rowStep[4] = {-1, 1, 0, 0};
      const int colStep[4] = {0, 0, -1, 1};
      for (int direction = 0; direction < 4; direction++) {
        int nextRow = row + rowStep[direction];
        int nextCol = col + colStep[direction];
        if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols) continue;
        if (grid[nextRow][nextCol] == '*') continue;
        if (distance[nextRow][nextCol] != -1) continue;
        distance[nextRow][nextCol] = base + 1;
        queueRow[tail] = nextRow;
        queueCol[tail] = nextCol;
        tail++;
      }
    }
    int answer = -1;
    if (goalRow >= 0) answer = distance[goalRow][goalCol];
    std::printf("%d\n", answer);
  }
  return 0;
}
