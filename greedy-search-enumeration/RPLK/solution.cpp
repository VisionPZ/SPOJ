#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

namespace {

constexpr int kBulkBytes = 1 << 20;
constexpr int kFlushBytes = 1 << 17;

char *inputData = nullptr;
long inputLength = 0;
long inputCursor = 0;

char outputBuffer[kFlushBytes];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

inline void appendChar(char value) {
  if (outputLength == kFlushBytes) {
    flushOutput();
  }
  outputBuffer[outputLength++] = value;
}

void appendText(const char *text) {
  for (; *text != '\0'; ++text) {
    appendChar(*text);
  }
}

void appendNumber(int64_t value) {
  char digits[24];
  int digitCount = 0;
  bool negative = value < 0;
  uint64_t magnitude = negative
      ? static_cast<uint64_t>(-(value + 1)) + 1
      : static_cast<uint64_t>(value);
  if (magnitude == 0) {
    digits[digitCount++] = '0';
  }
  while (magnitude > 0) {
    digits[digitCount++] =
        static_cast<char>('0' + static_cast<int>(magnitude % 10));
    magnitude /= 10;
  }
  if (negative) {
    appendChar('-');
  }
  while (digitCount > 0) {
    appendChar(digits[--digitCount]);
  }
}

void readInput() {
  size_t capacity = kBulkBytes;
  size_t length = 0;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  for (;;) {
    if (length + static_cast<size_t>(kBulkBytes) > capacity) {
      capacity *= 2;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    size_t got = std::fread(buffer + length, 1, kBulkBytes, stdin);
    length += got;
    if (got < static_cast<size_t>(kBulkBytes)) {
      break;
    }
  }
  inputData = buffer;
  inputLength = static_cast<long>(length);
}

inline int nextInt() {
  long cursor = inputCursor;
  bool negative = false;
  while (cursor < inputLength &&
         (inputData[cursor] < '0' || inputData[cursor] > '9')) {
    if (inputData[cursor] == '-') {
      negative = true;
    }
    ++cursor;
  }
  int value = 0;
  while (cursor < inputLength && inputData[cursor] >= '0' &&
         inputData[cursor] <= '9') {
    value = value * 10 + (inputData[cursor] - '0');
    ++cursor;
  }
  inputCursor = cursor;
  return negative ? -value : value;
}

}

int main() {
  readInput();
  if (inputLength == 0) {
    return 0;
  }
  std::vector<int> boardHeights;
  std::vector<int> boardStepCounts;
  std::vector<int64_t> stepsByHeight;
  int caseCount = nextInt();
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int boardCount = nextInt();
    int overlap = nextInt();
    int separatorHeight = nextInt();
    int64_t maxSteps = nextInt();
    int stepWidth = overlap + 1;
    if (static_cast<int>(boardHeights.size()) < boardCount) {
      boardHeights.resize(static_cast<size_t>(boardCount));
      boardStepCounts.resize(static_cast<size_t>(boardCount));
    }
    int highestHeight = 0;
    for (int boardIndex = 0; boardIndex < boardCount; ++boardIndex) {
      int height = nextInt();
      int width = nextInt();
      boardHeights[boardIndex] = height;
      boardStepCounts[boardIndex] = width / stepWidth;
      if (height > highestHeight) {
        highestHeight = height;
      }
    }
    stepsByHeight.assign(static_cast<size_t>(highestHeight) + 1, 0);
    for (int boardIndex = 0; boardIndex < boardCount; ++boardIndex) {
      stepsByHeight[boardHeights[boardIndex]] += boardStepCounts[boardIndex];
    }
    int64_t remainingSteps = maxSteps;
    int64_t totalHeight = 0;
    for (int heightCursor = highestHeight;
         heightCursor >= 0 && remainingSteps > 0; --heightCursor) {
      int64_t availableSteps = stepsByHeight[heightCursor];
      if (availableSteps == 0) {
        continue;
      }
      int64_t stepValue = static_cast<int64_t>(heightCursor) + separatorHeight;
      if (availableSteps > remainingSteps) {
        totalHeight += remainingSteps * stepValue;
        remainingSteps = 0;
      } else {
        totalHeight += availableSteps * stepValue;
        remainingSteps -= availableSteps;
      }
    }
    appendText("Scenario #");
    appendNumber(caseIndex);
    appendText(": ");
    appendNumber(totalHeight);
    appendChar('\n');
  }
  flushOutput();
  return 0;
}
