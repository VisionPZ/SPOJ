#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <cstdint>

namespace {

char *inputBuffer = nullptr;
size_t scanOffset = 0;

void loadWholeInput() {
  size_t capacity = 1u << 21;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  size_t used = 0;
  for (;;) {
    if (used + 2 >= capacity) {
      capacity <<= 1;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    size_t taken = std::fread(buffer + used, 1, capacity - used - 1, stdin);
    used += taken;
    if (taken == 0) break;
  }
  buffer[used] = '\0';
  inputBuffer = buffer;
}

inline int nextInteger() {
  const char *cursor = inputBuffer + scanOffset;
  while (*cursor && (*cursor < '0' || *cursor > '9')) ++cursor;
  int value = 0;
  while (*cursor >= '0' && *cursor <= '9') {
    value = value * 10 + (*cursor - '0');
    ++cursor;
  }
  scanOffset = static_cast<size_t>(cursor - inputBuffer);
  return value;
}

constexpr size_t outputCapacity = 1u << 17;
char outputBuffer[outputCapacity];
size_t outputUsed = 0;

inline void flushOutput() {
  if (outputUsed != 0) {
    std::fwrite(outputBuffer, 1, outputUsed, stdout);
    outputUsed = 0;
  }
}

inline void writeAnswer(long long value) {
  char digits[24];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  }
  while (value > 0) {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  for (int index = 0; index < (length >> 1); ++index) {
    char swapped = digits[index];
    digits[index] = digits[length - 1 - index];
    digits[length - 1 - index] = swapped;
  }
  digits[length++] = '\n';
  if (outputUsed + static_cast<size_t>(length) >= outputCapacity) flushOutput();
  std::memcpy(outputBuffer + outputUsed, digits, static_cast<size_t>(length));
  outputUsed += static_cast<size_t>(length);
}

struct QueryRecord {
  int leftEnd;
  int rightEnd;
  int timeIndex;
  int answerIndex;
  int leftBlock;
  int rightBlock;
};

int integerSquareRoot(int value) {
  int low = 0;
  int high = value < 65536 ? value : 65536;
  while (low < high) {
    int middle = low + (high - low + 1) / 2;
    if (static_cast<long long>(middle) * middle <= value) {
      low = middle;
    } else {
      high = middle - 1;
    }
  }
  return low;
}

int cubeRootFloor(long long value) {
  int low = 1;
  int high = 1;
  while (static_cast<long long>(high) * high * high <= value) high <<= 1;
  while (low < high) {
    int middle = low + (high - low) / 2;
    if (static_cast<long long>(middle) * middle * middle <= value) {
      low = middle + 1;
    } else {
      high = middle;
    }
  }
  return low - 1;
}

bool queryBefore(const QueryRecord &first, const QueryRecord &second) {
  if (first.leftBlock != second.leftBlock) return first.leftBlock < second.leftBlock;
  if (first.rightBlock != second.rightBlock) {
    if (first.leftBlock & 1) return first.rightBlock > second.rightBlock;
    return first.rightBlock < second.rightBlock;
  }
  if ((first.leftBlock + first.rightBlock) & 1) return first.timeIndex > second.timeIndex;
  return first.timeIndex < second.timeIndex;
}

}

int main() {
  loadWholeInput();

  const int problemCount = nextInteger();
  int *currentValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  int *initialValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  int largestDifficulty = 0;
  for (int position = 1; position <= problemCount; ++position) {
    int difficulty = nextInteger();
    currentValues[position] = difficulty;
    initialValues[position] = difficulty;
    if (difficulty > largestDifficulty) largestDifficulty = difficulty;
  }
  int *angerValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  for (int occurrence = 1; occurrence <= problemCount; ++occurrence) {
    angerValues[occurrence] = nextInteger();
  }
  const int operationCount = nextInteger();

  QueryRecord *queries = static_cast<QueryRecord *>(std::malloc(sizeof(QueryRecord) * (operationCount + 2)));
  int queryCount = 0;
  int *modificationPositions = static_cast<int *>(std::malloc(sizeof(int) * (operationCount + 2)));
  int *modificationPrevious = static_cast<int *>(std::malloc(sizeof(int) * (operationCount + 2)));
  int *modificationNext = static_cast<int *>(std::malloc(sizeof(int) * (operationCount + 2)));
  int updateCount = 0;
  for (int operationIndex = 0; operationIndex < operationCount; ++operationIndex) {
    const int operationType = nextInteger();
    const int firstArgument = nextInteger();
    const int secondArgument = nextInteger();
    if (operationType == 1) {
      QueryRecord &record = queries[queryCount];
      record.leftEnd = firstArgument;
      record.rightEnd = secondArgument;
      record.timeIndex = updateCount;
      record.answerIndex = queryCount;
      record.leftBlock = 0;
      record.rightBlock = 0;
      ++queryCount;
    } else {
      ++updateCount;
      modificationPositions[updateCount] = firstArgument;
      modificationPrevious[updateCount] = currentValues[firstArgument];
      modificationNext[updateCount] = secondArgument;
      currentValues[firstArgument] = secondArgument;
      if (secondArgument > largestDifficulty) largestDifficulty = secondArgument;
    }
  }

  if (queryCount == 0) {
    return 0;
  }

  int blockSize = std::max(1, integerSquareRoot(problemCount));
  if (updateCount != 0) {
    blockSize = std::max(1, cubeRootFloor(static_cast<long long>(problemCount) * problemCount));
  }
  for (int queryIndex = 0; queryIndex < queryCount; ++queryIndex) {
    queries[queryIndex].leftBlock = queries[queryIndex].leftEnd / blockSize;
    queries[queryIndex].rightBlock = queries[queryIndex].rightEnd / blockSize;
  }
  std::sort(queries, queries + queryCount, queryBefore);

  int *workingValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  std::memcpy(workingValues + 1, initialValues + 1, sizeof(int) * static_cast<size_t>(problemCount));
  int *occurrenceCounts = static_cast<int *>(std::malloc(sizeof(int) * (largestDifficulty + 2)));
  std::memset(occurrenceCounts, 0, sizeof(int) * static_cast<size_t>(largestDifficulty + 2));

  long long *answers = static_cast<long long *>(std::malloc(sizeof(long long) * (queryCount + 2)));

  long long activeScore = 0;
  int activeLeft = 1;
  int activeRight = 0;
  int activeTime = 0;

  int *__restrict counts = occurrenceCounts;
  int *__restrict work = workingValues;
  const int *__restrict anger = angerValues;

  for (int queryIndex = 0; queryIndex < queryCount; ++queryIndex) {
    const int targetLeft = queries[queryIndex].leftEnd;
    const int targetRight = queries[queryIndex].rightEnd;
    const int targetTime = queries[queryIndex].timeIndex;
    while (activeTime < targetTime) {
      ++activeTime;
      const int position = modificationPositions[activeTime];
      const int replacement = modificationNext[activeTime];
      if (position >= activeLeft && position <= activeRight) {
        const int difficulty = work[position];
        const int remaining = --counts[difficulty];
        activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
        work[position] = replacement;
        const int grown = ++counts[replacement];
        activeScore += static_cast<long long>(replacement) * anger[grown];
      } else {
        work[position] = replacement;
      }
    }
    while (activeTime > targetTime) {
      const int position = modificationPositions[activeTime];
      const int previous = modificationPrevious[activeTime];
      if (position >= activeLeft && position <= activeRight) {
        const int difficulty = work[position];
        const int remaining = --counts[difficulty];
        activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
        work[position] = previous;
        const int grown = ++counts[previous];
        activeScore += static_cast<long long>(previous) * anger[grown];
      } else {
        work[position] = previous;
      }
      --activeTime;
    }
    while (activeLeft > targetLeft) {
      --activeLeft;
      const int difficulty = work[activeLeft];
      const int grown = ++counts[difficulty];
      activeScore += static_cast<long long>(difficulty) * anger[grown];
    }
    while (activeRight < targetRight) {
      ++activeRight;
      const int difficulty = work[activeRight];
      const int grown = ++counts[difficulty];
      activeScore += static_cast<long long>(difficulty) * anger[grown];
    }
    while (activeLeft < targetLeft) {
      const int difficulty = work[activeLeft];
      const int remaining = --counts[difficulty];
      activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
      ++activeLeft;
    }
    while (activeRight > targetRight) {
      const int difficulty = work[activeRight];
      const int remaining = --counts[difficulty];
      activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
      --activeRight;
    }
    answers[queries[queryIndex].answerIndex] = activeScore;
  }

  for (int answerIndex = 0; answerIndex < queryCount; ++answerIndex) {
    writeAnswer(answers[answerIndex]);
  }

  flushOutput();
  return 0;
}
