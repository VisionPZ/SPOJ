#include <cstdio>
#include <cstring>

const int maxDimension = 22;
const int maxSize = maxDimension * maxDimension;
const int bufferSize = 1 << 18;

char grid[maxDimension][maxDimension];
int queueRow[maxSize];
int queueCol[maxSize];
int visited[maxDimension][maxDimension];
int rowCount;
int colCount;

int main() {
  static char inputBuffer[bufferSize];
  size_t bytesRead = fread(inputBuffer, 1, bufferSize, stdin);
  int scanPos = 0;

  auto nextInt = [&]() -> int {
    while (scanPos < (int)bytesRead &&
           (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9'))
      scanPos += 1;
    int value = 0;
    while (scanPos < (int)bytesRead &&
           inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
      value = value * 10 + inputBuffer[scanPos] - 48;
      scanPos += 1;
    }
    return value;
  };

  auto nextLine = [&]() {
    while (scanPos < (int)bytesRead && inputBuffer[scanPos] != '.' && inputBuffer[scanPos] != 'X')
      scanPos += 1;
  };

  static char outputBuffer[bufferSize];
  int outputPos = 0;

  auto flush = [&]() {
    fwrite(outputBuffer, 1, outputPos, stdout);
    outputPos = 0;
  };

  auto appendInt = [&](int value) {
    if (outputPos + 16 > bufferSize) flush();
    int pos = outputPos + 15;
    int end = pos;
    if (value == 0) {
      outputBuffer[outputPos] = '0';
      outputPos += 1;
      return;
    }
    while (value > 0) {
      outputBuffer[pos] = '0' + (value % 10);
      value /= 10;
      pos -= 1;
    }
    int count = end - pos;
    for (int i = 0; i < count; i++)
      outputBuffer[outputPos + i] = outputBuffer[pos + 1 + i];
    outputPos += count;
  };

  while (true) {
    rowCount = nextInt();
    colCount = nextInt();
    int clickRow = nextInt();
    int clickCol = nextInt();
    if (rowCount == 0 && colCount == 0 && clickRow == 0 && clickCol == 0)
      break;

    for (int rowIndex = 0; rowIndex < rowCount; rowIndex++) {
      nextLine();
      for (int colIndex = 0; colIndex < colCount; colIndex++)
        grid[rowIndex][colIndex] = inputBuffer[scanPos + colIndex];
      scanPos += colCount;
    }
    for (int rowIndex = 0; rowIndex < rowCount; rowIndex++)
      for (int colIndex = 0; colIndex < colCount; colIndex++)
        visited[rowIndex][colIndex] = 0;

    int startRow = clickRow - 1;
    int startCol = clickCol - 1;
    int perimeter = 0;
    if (grid[startRow][startCol] != 'X') {
      appendInt(perimeter);
      outputBuffer[outputPos] = '\n';
      outputPos += 1;
      continue;
    }
    int queueHead = 0;
    int queueTail = 0;
    queueRow[queueTail] = startRow;
    queueCol[queueTail] = startCol;
    queueTail += 1;
    visited[startRow][startCol] = 1;

    const int deltaRow[] = {-1, -1, -1, 0, 0, 1, 1, 1};
    const int deltaCol[] = {-1, 0, 1, -1, 1, -1, 0, 1};

    while (queueHead < queueTail) {
      int currentRow = queueRow[queueHead];
      int currentCol = queueCol[queueHead];
      queueHead += 1;
      perimeter += 4;
      if (currentRow > 0 && grid[currentRow - 1][currentCol] == 'X')
        perimeter -= 1;
      if (currentRow + 1 < rowCount && grid[currentRow + 1][currentCol] == 'X')
        perimeter -= 1;
      if (currentCol > 0 && grid[currentRow][currentCol - 1] == 'X')
        perimeter -= 1;
      if (currentCol + 1 < colCount && grid[currentRow][currentCol + 1] == 'X')
        perimeter -= 1;

      for (int dirIndex = 0; dirIndex < 8; dirIndex++) {
        int nextRow = currentRow + deltaRow[dirIndex];
        int nextCol = currentCol + deltaCol[dirIndex];
        if (nextRow < 0 || nextRow >= rowCount || nextCol < 0 || nextCol >= colCount)
          continue;
        if (grid[nextRow][nextCol] != 'X')
          continue;
        if (visited[nextRow][nextCol])
          continue;
        visited[nextRow][nextCol] = 1;
        queueRow[queueTail] = nextRow;
        queueCol[queueTail] = nextCol;
        queueTail += 1;
      }
    }

    appendInt(perimeter);
    outputBuffer[outputPos] = '\n';
    outputPos += 1;
  }

  flush();
  return 0;
}