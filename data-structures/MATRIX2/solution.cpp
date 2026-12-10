#include <cstdio>
#include <cstring>
#include <climits>

namespace {

const int maxSide = 1002;
const int inputCapacity = 1 << 22;

int matrix[maxSide][maxSide];
int prefixSum[maxSide][maxSide];
int blockSum[maxSide][maxSide];
int rowMinimum[maxSide][maxSide];
int windowMinimum[maxSide][maxSide];
int dequeStore[maxSide];

char inputData[inputCapacity];
int inputLength = 0;
int scanPos = 0;

int nextInt() {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') ++scanPos;
  int value = 0;
  while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}

int rectangleSum(int row, int col, int height, int width) {
  return prefixSum[row + height][col + width] - prefixSum[row][col + width]
       - prefixSum[row + height][col] + prefixSum[row][col];
}

void slidingMinimumRows(int rowCount, int colCount, int windowWidth,
                        int source[][maxSide], int target[][maxSide]) {
  for (int row = 0; row < rowCount; ++row) {
    int head = 0;
    int tail = 0;
    for (int col = 0; col < colCount; ++col) {
      int value = source[row][col];
      while (tail > head && source[row][dequeStore[tail - 1]] >= value) --tail;
      dequeStore[tail++] = col;
      if (dequeStore[head] <= col - windowWidth) ++head;
      if (col >= windowWidth - 1) target[row][col - windowWidth + 1] = source[row][dequeStore[head]];
    }
  }
}

void slidingMinimumColumns(int rowCount, int colCount, int windowHeight,
                           int source[][maxSide], int target[][maxSide]) {
  for (int col = 0; col < colCount; ++col) {
    int head = 0;
    int tail = 0;
    for (int row = 0; row < rowCount; ++row) {
      int value = source[row][col];
      while (tail > head && source[dequeStore[tail - 1]][col] >= value) --tail;
      dequeStore[tail++] = row;
      if (dequeStore[head] <= row - windowHeight) ++head;
      if (row >= windowHeight - 1) target[row - windowHeight + 1][col] = source[dequeStore[head]][col];
    }
  }
}

void run() {
  int testCount = nextInt();
  while (testCount-- > 0) {
    int rows = nextInt();
    int cols = nextInt();
    int qRows = nextInt();
    int qCols = nextInt();
    int kRows = nextInt();
    int kCols = nextInt();
    for (int row = 0; row < rows; ++row) {
      int value = nextInt();
      for (int col = 0; col < cols; ++col) {
        matrix[row][col] = value;
        value = (value * 71 + 17) % 100 + 1;
      }
    }
    for (int row = 0; row < rows; ++row) {
      for (int col = 0; col < cols; ++col) {
        prefixSum[row + 1][col + 1] = matrix[row][col] + prefixSum[row][col + 1]
            + prefixSum[row + 1][col] - prefixSum[row][col];
      }
    }
    int bestDifference = INT_MIN;
    if (kRows == 0 || kCols == 0) {
      for (int row = 0; row + qRows <= rows; ++row) {
        for (int col = 0; col + qCols <= cols; ++col) {
          int value = rectangleSum(row, col, qRows, qCols);
          if (value > bestDifference) bestDifference = value;
        }
      }
    } else {
      int blockRows = rows - kRows + 1;
      int blockCols = cols - kCols + 1;
      for (int row = 0; row < blockRows; ++row) {
        for (int col = 0; col < blockCols; ++col) {
          blockSum[row][col] = rectangleSum(row, col, kRows, kCols);
        }
      }
      int windowRows = qRows - kRows - 1;
      int windowCols = qCols - kCols - 1;
      slidingMinimumRows(blockRows, blockCols, windowCols, blockSum, rowMinimum);
      int horizontalCount = blockCols - windowCols + 1;
      slidingMinimumColumns(blockRows, horizontalCount, windowRows, rowMinimum, windowMinimum);
      for (int row = 0; row + qRows <= rows; ++row) {
        for (int col = 0; col + qCols <= cols; ++col) {
          int value = rectangleSum(row, col, qRows, qCols) - windowMinimum[row + 1][col + 1];
          if (value > bestDifference) bestDifference = value;
        }
      }
    }
    printf("%d\n", bestDifference);
  }
}

}

int main() {
  int got = 0;
  while ((got = (int)fread(inputData + inputLength, 1, inputCapacity - 1 - inputLength, stdin)) > 0) {
    inputLength += got;
  }
  inputData[inputLength] = '\0';
  run();
  return 0;
}
