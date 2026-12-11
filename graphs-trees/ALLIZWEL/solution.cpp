#include <cstdio>
#include <cstring>

static const char target[] = "ALLIZZWELL";
static const int targetLength = 10;

static int rows, columns;
static char grid[105][105];
static bool visited[105][105];

static bool search(int row, int column, int position) {
  if (position == targetLength) return true;
  for (int rowStep = -1; rowStep <= 1; rowStep++) {
    for (int columnStep = -1; columnStep <= 1; columnStep++) {
      if (rowStep == 0 && columnStep == 0) continue;
      const int nextRow = row + rowStep;
      const int nextColumn = column + columnStep;
      if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) continue;
      if (visited[nextRow][nextColumn] || grid[nextRow][nextColumn] != target[position]) continue;
      visited[nextRow][nextColumn] = true;
      if (search(nextRow, nextColumn, position + 1)) return true;
      visited[nextRow][nextColumn] = false;
    }
  }
  return false;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    if (std::scanf("%d %d", &rows, &columns) != 2) return 0;
    static int available[128];
    std::memset(available, 0, sizeof(available));
    for (int row = 0; row < rows; row++) {
      if (std::scanf("%104s", grid[row]) != 1) return 0;
      for (int column = 0; column < columns; column++) available[static_cast<unsigned char>(grid[row][column])]++;
    }
    bool possible = true;
    for (int position = 0; position < targetLength; position++) {
      if (available[static_cast<unsigned char>(target[position])] <= 0) possible = false;
      available[static_cast<unsigned char>(target[position])]--;
    }
    bool found = false;
    if (possible) {
      std::memset(visited, 0, sizeof(visited));
      for (int row = 0; row < rows && !found; row++) {
        for (int column = 0; column < columns && !found; column++) {
          if (grid[row][column] != 'A') continue;
          visited[row][column] = true;
          if (search(row, column, 1)) found = true;
          visited[row][column] = false;
        }
      }
    }
    std::printf("%s\n", found ? "YES" : "NO");
  }
  return 0;
}
