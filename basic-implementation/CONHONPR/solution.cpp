#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int rows, cols;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    static int grid[100][100];
    for (int row = 0; row < rows; row++) {
      for (int col = 0; col < cols; col++) {
        if (std::scanf("%d", &grid[row][col]) != 1) return 0;
      }
    }
    bool flagged[101] = {false};
    for (int row = 0; row < rows; row++) {
      for (int col = 0; col < cols; col++) {
        int team = grid[row][col];
        if (team < 0) continue;
        for (int dr = -1; dr <= 1; dr++) {
          for (int dc = -1; dc <= 1; dc++) {
            if (dr == 0 && dc == 0) continue;
            int nr = row + dr;
            int nc = col + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == team) flagged[team] = true;
          }
        }
      }
    }
    int answer = 0;
    for (int id = 0; id <= 100; id++) {
      if (flagged[id]) answer++;
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
