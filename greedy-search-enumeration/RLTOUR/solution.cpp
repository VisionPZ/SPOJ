#pragma GCC optimize("O3")
#include <algorithm>
#include <cstdio>

namespace {

constexpr int readBlockBytes = 1 << 16;
constexpr int writeBlockBytes = 1 << 17;
constexpr int dollCapacity = 512;

char readBlock[readBlockBytes];
int readLength = 0;
int readPos = 0;

inline int takeChar() {
  if (readPos == readLength) {
    readLength = static_cast<int>(fread(readBlock, 1, readBlockBytes, stdin));
    readPos = 0;
    if (readLength <= 0) return -1;
  }
  return static_cast<unsigned char>(readBlock[readPos++]);
}

bool nextInteger(long long &result) {
  int ch = takeChar();
  while (ch != -1 && ch != '-' && (ch < '0' || ch > '9')) ch = takeChar();
  if (ch == -1) return false;
  bool negative = false;
  if (ch == '-') {
    negative = true;
    ch = takeChar();
    while (ch != -1 && (ch < '0' || ch > '9')) ch = takeChar();
    if (ch == -1) return false;
  }
  long long value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = takeChar();
  }
  result = negative ? -value : value;
  return true;
}

char writeBlock[writeBlockBytes];
int writeLength = 0;

void flushOutput() {
  if (writeLength > 0) {
    fwrite(writeBlock, 1, static_cast<size_t>(writeLength), stdout);
    writeLength = 0;
  }
}

inline void reserveRoom(int needed) {
  if (writeLength + needed > writeBlockBytes) flushOutput();
}

void appendCharacter(char symbol) {
  reserveRoom(1);
  writeBlock[writeLength++] = symbol;
}

void appendInteger(long long value) {
  char digits[24];
  int digitCount = 0;
  if (value < 0) {
    appendCharacter('-');
    value = -value;
  }
  do {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  reserveRoom(digitCount);
  while (digitCount > 0) writeBlock[writeLength++] = digits[--digitCount];
}

long long heightAtPlace[dollCapacity];
long long containmentCount[dollCapacity];
long long groupValue[dollCapacity];
int groupPopulation[dollCapacity];
int aliveCount[dollCapacity + 1];

}

int main() {
  long long caseCount = 0;
  if (!nextInteger(caseCount)) return 0;
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    long long declaredCount = 0;
    if (!nextInteger(declaredCount)) break;
    int dollCount = 0;
    if (declaredCount > 0) {
      dollCount = declaredCount < dollCapacity
                      ? static_cast<int>(declaredCount)
                      : dollCapacity - 1;
    }
    for (int dollIndex = 0; dollIndex < dollCount; ++dollIndex) {
      long long height = 0;
      if (!nextInteger(height)) return 0;
      heightAtPlace[dollIndex] = height;
    }
    for (int place = 0; place < dollCount; ++place) {
      long long earlierContainers = 0;
      if (!nextInteger(earlierContainers)) return 0;
      containmentCount[place] = earlierContainers;
    }
    if (dollCount == 0) {
      appendCharacter('\n');
      continue;
    }
    std::sort(heightAtPlace, heightAtPlace + dollCount);
    int groupCount = 0;
    for (int dollIndex = 0; dollIndex < dollCount; ++dollIndex) {
      if (dollIndex == 0 ||
          heightAtPlace[dollIndex] != heightAtPlace[dollIndex - 1]) {
        groupValue[groupCount] = heightAtPlace[dollIndex];
        groupPopulation[groupCount] = 1;
        ++groupCount;
      } else {
        ++groupPopulation[groupCount - 1];
      }
    }
    aliveCount[0] = 0;
    for (int groupIndex = 0; groupIndex < groupCount; ++groupIndex) {
      aliveCount[groupIndex + 1] = groupPopulation[groupIndex];
    }
    for (int treeIndex = 1; treeIndex <= groupCount; ++treeIndex) {
      const int parentIndex = treeIndex + (treeIndex & -treeIndex);
      if (parentIndex <= groupCount) aliveCount[parentIndex] += aliveCount[treeIndex];
    }
    int highestStep = 1;
    while (highestStep * 2 <= groupCount) highestStep *= 2;
    int remainingCount = dollCount;
    for (int place = dollCount - 1; place >= 0; --place) {
      long long rank = containmentCount[place] + 1;
      if (rank > remainingCount) rank = remainingCount;
      if (rank < 1) rank = 1;
      const int fromSmallest = remainingCount - static_cast<int>(rank) + 1;
      int foundIndex = 0;
      int prefixCount = 0;
      for (int step = highestStep; step > 0; step >>= 1) {
        const int nextIndex = foundIndex + step;
        if (nextIndex <= groupCount &&
            prefixCount + aliveCount[nextIndex] < fromSmallest) {
          foundIndex = nextIndex;
          prefixCount += aliveCount[nextIndex];
        }
      }
      heightAtPlace[place] = groupValue[foundIndex];
      for (int updateIndex = foundIndex + 1; updateIndex <= groupCount;
           updateIndex += updateIndex & -updateIndex) {
        --aliveCount[updateIndex];
      }
      --remainingCount;
    }
    for (int place = 0; place < dollCount; ++place) {
      if (place > 0) appendCharacter(' ');
      appendInteger(heightAtPlace[place]);
    }
    appendCharacter('\n');
  }
  flushOutput();
  return 0;
}
