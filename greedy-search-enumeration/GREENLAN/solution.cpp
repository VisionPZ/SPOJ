#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")
#pragma GCC target("popcnt")
#include <cstdint>
#include <cstdio>
#include <cstring>

namespace {

const int maxSize = 300;
const int maxWords = 5;
const int flushLimit = 1 << 16;

typedef uint64_t Word;
typedef Word Mask[maxWords];

char inputData[1 << 24];
int inputLength;
int scanPos;
char outputData[flushLimit + 64];
int outputLength;
int landSize;
int lastLineWord;

Mask columnValid;
Mask lineValid;
Mask lineTopBit;
Mask landRow[maxSize + 2];
Mask horizontalFree[maxSize + 1];
Mask verticalFree[maxSize];
int nextLakeRow[maxSize + 1];
int identEnd[maxSize];

int readInteger() {
  while (scanPos < inputLength &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  int value = 0;
  while (scanPos < inputLength && inputData[scanPos] >= '0' &&
         inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}

int readLandRow(int rowIndex) {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') {
    ++scanPos;
  }
  const char *source = inputData + scanPos;
  Word bits[maxWords];
  for (int word = 0; word < maxWords; ++word) {
    bits[word] = 0;
  }
  int column = 0;
  while (column + 8 <= landSize) {
    Word eight = static_cast<Word>(source[column] == '.') |
                 (static_cast<Word>(source[column + 1] == '.') << 1) |
                 (static_cast<Word>(source[column + 2] == '.') << 2) |
                 (static_cast<Word>(source[column + 3] == '.') << 3) |
                 (static_cast<Word>(source[column + 4] == '.') << 4) |
                 (static_cast<Word>(source[column + 5] == '.') << 5) |
                 (static_cast<Word>(source[column + 6] == '.') << 6) |
                 (static_cast<Word>(source[column + 7] == '.') << 7);
    bits[column >> 6] |= eight << (column & 63);
    column += 8;
  }
  while (column < landSize) {
    if (source[column] == '.') {
      bits[column >> 6] |= static_cast<Word>(1) << (column & 63);
    }
    ++column;
  }
  scanPos += landSize;
  int landCells = 0;
  for (int word = 0; word < maxWords; ++word) {
    landRow[rowIndex][word] = bits[word];
    landCells += __builtin_popcountll(bits[word]);
  }
  return landCells;
}

void appendNumber(int64_t value) {
  if (outputLength > flushLimit) {
    fwrite(outputData, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
  char digits[24];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount++] = '0';
  }
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  while (digitCount > 0) {
    outputData[outputLength++] = digits[--digitCount];
  }
  outputData[outputLength++] = '\n';
}

inline int64_t pairCount(int lines) {
  return static_cast<int64_t>(lines) * (lines - 1) / 2;
}

struct BandMemo {
  Mask wall;
  Mask side;
  Word tag;
  int64_t count;
};

BandMemo memoTable[4];
int memoNext;

int64_t countBand(const Mask wall, const Mask side) {
  int prefix = 0;
  int runBase = 0;
  int64_t total = 0;
  for (int word = 0; word <= lastLineWord; ++word) {
    Word sideBits = side[word];
    Word blocked = columnValid[word] & ~wall[word];
    while (blocked != 0) {
      int bit = __builtin_ctzll(blocked);
      Word lowMask = (bit == 63)
                         ? ~static_cast<Word>(0)
                         : ((static_cast<Word>(1) << (bit + 1)) - 1);
      int upToHere = prefix + __builtin_popcountll(sideBits & lowMask);
      total += pairCount(upToHere - runBase);
      runBase = upToHere;
      blocked &= blocked - 1;
    }
    prefix += __builtin_popcountll(sideBits & lineValid[word]);
  }
  total += pairCount(prefix - runBase);
  return total;
}

Word maskTag(const Mask wall, const Mask side) {
  return (side[0] + (wall[0] << 1) + (side[lastLineWord] << 2) +
          wall[lastLineWord] + (side[1] << 4)) ^ (side[2] << 7);
}

int64_t bandCount(const Mask wall, const Mask side) {
  Word tag = maskTag(wall, side);
  int slot = static_cast<int>(tag & 3);
  if (memoTable[slot].count >= 0 && memoTable[slot].tag == tag) {
    bool same = true;
    for (int word = 0; word < maxWords; ++word) {
      if (memoTable[slot].side[word] != side[word] ||
          memoTable[slot].wall[word] != wall[word]) {
        same = false;
        break;
      }
    }
    if (same) {
      return memoTable[slot].count;
    }
  }
  int64_t value = countBand(wall, side);
  for (int word = 0; word < maxWords; ++word) {
    memoTable[slot].wall[word] = wall[word];
    memoTable[slot].side[word] = side[word];
  }
  memoTable[slot].tag = tag;
  memoTable[slot].count = value;
  return value;
}

int64_t solveCase() {
  for (int word = 0; word < maxWords; ++word) {
    columnValid[word] = 0;
    lineValid[word] = 0;
    lineTopBit[word] = 0;
  }
  for (int column = 0; column < landSize; ++column) {
    columnValid[column >> 6] |= static_cast<Word>(1) << (column & 63);
  }
  lastLineWord = landSize >> 6;
  for (int word = 0; word <= lastLineWord; ++word) {
    lineValid[word] = columnValid[word];
  }
  lineValid[lastLineWord] |= static_cast<Word>(1) << (landSize & 63);
  lineTopBit[lastLineWord] = static_cast<Word>(1) << (landSize & 63);
  for (int word = 0; word < maxWords; ++word) {
    landRow[0][word] = columnValid[word];
    landRow[landSize + 1][word] = columnValid[word];
  }

  for (int slot = 0; slot < 4; ++slot) {
    memoTable[slot].count = -1;
  }
  memoNext = 0;
  int landCells = 0;
  for (int row = 0; row < landSize; ++row) {
    landCells += readLandRow(row + 1);
  }
  if (landCells == landSize * landSize) {
    int64_t halfPairs = static_cast<int64_t>(landSize) * (landSize + 1) / 2;
    return halfPairs * halfPairs;
  }

  for (int line = 0; line <= landSize; ++line) {
    for (int word = 0; word < maxWords; ++word) {
      horizontalFree[line][word] = landRow[line][word] & landRow[line + 1][word];
    }
  }
  for (int row = 0; row < landSize; ++row) {
    Word carry = 1;
    for (int word = 0; word < maxWords; ++word) {
      Word low = landRow[row + 1][word];
      Word shifted = (low << 1) | carry;
      carry = low >> 63;
      verticalFree[row][word] = shifted & (low | lineTopBit[word]);
    }
  }

  nextLakeRow[landSize] = landSize;
  for (int row = landSize - 1; row >= 0; --row) {
    bool allLand = true;
    for (int word = 0; word < maxWords; ++word) {
      if (landRow[row + 1][word] != columnValid[word]) {
        allLand = false;
        break;
      }
    }
    nextLakeRow[row] = allLand ? nextLakeRow[row + 1] : row;
  }
  identEnd[landSize - 1] = landSize - 1;
  for (int row = landSize - 2; row >= 0; --row) {
    bool same = true;
    for (int word = 0; word < maxWords; ++word) {
      if (landRow[row + 1][word] != landRow[row + 2][word]) {
        same = false;
        break;
      }
    }
    identEnd[row] = same ? identEnd[row + 1] : row;
  }

  int64_t total = 0;
  for (int top = 0; top < landSize; ++top) {
    Mask side;
    Mask wall;
    for (int word = 0; word < maxWords; ++word) {
      side[word] = verticalFree[top][word];
      wall[word] = horizontalFree[top][word] & horizontalFree[top + 1][word];
    }
    int sideCount = 0;
    for (int word = 0; word <= lastLineWord; ++word) {
      sideCount += __builtin_popcountll(side[word]);
    }
    if (sideCount < 2) {
      continue;
    }
    int64_t bandTotal = bandCount(wall, side);
    total += bandTotal;
    int end = identEnd[top];
    if (end > top) {
      total += bandTotal * (end - 1 - top);
    }
    int bottom = (end > top) ? end : top + 1;
    while (bottom < landSize) {
      for (int word = 0; word <= lastLineWord; ++word) {
        Word lost = side[word] & ~verticalFree[bottom][word];
        sideCount -= __builtin_popcountll(lost);
        side[word] &= verticalFree[bottom][word];
      }
      if (sideCount < 2) {
        break;
      }
      for (int word = 0; word < maxWords; ++word) {
        wall[word] = horizontalFree[top][word] & horizontalFree[bottom + 1][word];
      }
      bandTotal = bandCount(wall, side);
      total += bandTotal;
      int lastSame = nextLakeRow[bottom - 1] - 2;
      if (lastSame > bottom) {
        total += bandTotal * (lastSame - bottom);
        bottom = lastSame + 1;
      } else {
        ++bottom;
      }
    }
  }
  return total;
}

}

int main() {
  inputLength = static_cast<int>(fread(inputData, 1, sizeof(inputData), stdin));
  scanPos = 0;
  int caseCount = readInteger();
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    landSize = readInteger();
    if (landSize <= 0) {
      appendNumber(0);
      continue;
    }
    appendNumber(solveCase());
  }
  if (outputLength > 0) {
    fwrite(outputData, 1, static_cast<size_t>(outputLength), stdout);
  }
  return 0;
}
