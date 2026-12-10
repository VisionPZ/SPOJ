#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstring>

namespace {
constexpr int MAX_VALUE = 1000000;
constexpr int MAX_CASES = 100000;
constexpr int MAX_SQUARE_ROOT = 1000;
constexpr size_t INPUT_CAPACITY = 1 << 20;
constexpr size_t OUTPUT_CAPACITY = 1 << 17;

uint8_t isWinning[MAX_VALUE + 1];
int queryValues[MAX_CASES];
int squareValues[MAX_SQUARE_ROOT];
char inputBuffer[INPUT_CAPACITY];
char outputBuffer[OUTPUT_CAPACITY];

inline int readInteger(const char *data, size_t length, size_t &cursor) {
  while (cursor < length && (data[cursor] < '0' || data[cursor] > '9')) {
    ++cursor;
  }
  int value = 0;
  while (cursor < length && data[cursor] >= '0' && data[cursor] <= '9') {
    value = value * 10 + (data[cursor] - '0');
    ++cursor;
  }
  return value;
}
}

int main() {
  size_t inputLength = fread(inputBuffer, 1, INPUT_CAPACITY, stdin);
  size_t cursor = 0;
  int caseCount = readInteger(inputBuffer, inputLength, cursor);
  if (caseCount < 0) {
    caseCount = 0;
  }
  if (caseCount > MAX_CASES) {
    caseCount = MAX_CASES;
  }
  int largestNumber = 0;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    int number = readInteger(inputBuffer, inputLength, cursor);
    queryValues[caseIndex] = number;
    if (number > largestNumber) {
      largestNumber = number;
    }
  }
  int squareCount = 0;
  for (int root = 1; root <= MAX_SQUARE_ROOT; ++root) {
    int square = root * root;
    if (square > largestNumber) {
      break;
    }
    squareValues[squareCount] = square;
    ++squareCount;
  }
  for (int number = 0; number <= largestNumber; ++number) {
    if (isWinning[number]) {
      continue;
    }
    for (int squareIndex = 0; squareIndex < squareCount; ++squareIndex) {
      int target = number + squareValues[squareIndex];
      if (target > largestNumber) {
        break;
      }
      isWinning[target] = 1;
    }
  }
  size_t outputLength = 0;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    if (outputLength + 8 > OUTPUT_CAPACITY) {
      fwrite(outputBuffer, 1, outputLength, stdout);
      outputLength = 0;
    }
    if (isWinning[queryValues[caseIndex]]) {
      memcpy(outputBuffer + outputLength, "Win\n", 4);
      outputLength += 4;
    } else {
      memcpy(outputBuffer + outputLength, "Lose\n", 5);
      outputLength += 5;
    }
  }
  fwrite(outputBuffer, 1, outputLength, stdout);
  return 0;
}
