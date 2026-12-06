#include <stdio.h>
#include <string.h>

int boardRows, boardCols, totalCells;
int visited[26];
int solutionRow[26];
int solutionCol[26];
int tourFound;

int sortedDr[8] = {-1, 1, -2, 2, -2, 2, -1, 1};
int sortedDc[8] = {-2, -2, -1, -1, 1, 1, 2, 2};

void search(int currentRow, int currentCol, int depth) {
  solutionRow[depth] = currentRow;
  solutionCol[depth] = currentCol;
  if (tourFound) return;
  if (depth == totalCells - 1) {
    tourFound = 1;
    return;
  }
  int moveIndex, nextRow, nextCol, cellIndex;
  for (moveIndex = 0; moveIndex < 8; moveIndex++) {
    nextRow = currentRow + sortedDr[moveIndex];
    nextCol = currentCol + sortedDc[moveIndex];
    if (nextRow >= 0 && nextRow < boardRows && nextCol >= 0 && nextCol < boardCols) {
      cellIndex = nextRow * boardCols + nextCol;
      if (visited[cellIndex] == 0) {
        visited[cellIndex] = 1;
        search(nextRow, nextCol, depth + 1);
        if (tourFound) return;
        visited[cellIndex] = 0;
      }
    }
  }
}

int isImpossible() {
  if (totalCells == 1) return 0;
  if (boardRows == 1 || boardCols == 1) return 1;
  if (boardRows == 2 || boardCols == 2) return 1;
  if (boardRows == 3 && boardCols == 3) return 1;
  if (boardRows == 3 && boardCols == 5) return 1;
  if (boardRows == 3 && boardCols == 6) return 1;
  if (boardRows == 5 && boardCols == 3) return 1;
  if (boardRows == 6 && boardCols == 3) return 1;
  if (boardRows == 4 && boardCols == 4) return 1;
  return 0;
}

int main() {
  int testCount, colIndex, rowIndex, moveIndex;
  scanf("%d", &testCount);
  while (testCount--) {
    scanf("%d %d", &boardRows, &boardCols);
    totalCells = boardRows * boardCols;
    if (totalCells == 1) {
      printf("A1\n");
      continue;
    }
    if (isImpossible()) {
      printf("-1\n");
      continue;
    }
    tourFound = 0;
    for (colIndex = 0; colIndex < boardCols && tourFound == 0; colIndex++) {
      for (rowIndex = 0; rowIndex < boardRows && tourFound == 0; rowIndex++) {
        memset(visited, 0, sizeof(visited));
        visited[rowIndex * boardCols + colIndex] = 1;
        search(rowIndex, colIndex, 0);
        if (tourFound) {
          for (moveIndex = 0; moveIndex < totalCells; moveIndex++) {
            putchar('A' + solutionCol[moveIndex]);
            printf("%d", solutionRow[moveIndex] + 1);
          }
          putchar('\n');
        }
      }
    }
    if (tourFound == 0) printf("-1\n");
  }
  return 0;
}