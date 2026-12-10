#pragma GCC optimize("O3")
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

static const int unreachableValue = 255;

static char *inputBlock = nullptr;
static size_t inputLength = 0;
static size_t inputPosition = 0;

static uint8_t bitCounts[256];

struct WidthTable {
  int width = 0;
  int rowCount = 0;
  int rowMask = 0;
  int stateCount = 0;
  int classCount = 0;
  bool ready = false;
  std::vector<uint16_t> classOfPair;
  std::vector<uint32_t> classCode;
  std::vector<uint32_t> lowerInfo;
  std::vector<uint16_t> lowerList;
  std::vector<uint8_t> atLeastOne;
  std::vector<uint8_t> atLeastTwo;
  std::vector<uint8_t> atLeastThree;
  std::vector<int> firstStart;
  std::vector<uint16_t> firstState;
};

static WidthTable widthTables[9];

static uint16_t firstBuffer[1 << 16];
static uint16_t secondBuffer[1 << 16];
static int firstActive[1 << 16];
static int secondActive[1 << 16];

static char outputBlock[1 << 17];
static size_t outputLength = 0;

static void LoadInput() {
  size_t capacity = 1u << 20;
  size_t used = 0;
  char *block = static_cast<char *>(std::malloc(capacity));
  for (;;) {
    size_t got = std::fread(block + used, 1, capacity - used, stdin);
    used += got;
    if (used < capacity) break;
    capacity <<= 1;
    block = static_cast<char *>(std::realloc(block, capacity));
  }
  inputBlock = block;
  inputLength = used;
}

static int ReadInt() {
  size_t position = inputPosition;
  while (position < inputLength &&
         (inputBlock[position] < '0' || inputBlock[position] > '9')) {
    ++position;
  }
  int value = 0;
  while (position < inputLength && inputBlock[position] >= '0' &&
         inputBlock[position] <= '9') {
    value = value * 10 + (inputBlock[position] - '0');
    ++position;
  }
  inputPosition = position;
  return value;
}

static uint32_t ReadRow(int width) {
  size_t position = inputPosition;
  while (position < inputLength &&
         static_cast<unsigned char>(inputBlock[position]) <= 32) {
    ++position;
  }
  uint32_t rowMask = 0;
  for (int column = 0; column < width; ++column) {
    if (inputBlock[position] == '#') {
      rowMask |= 1u << column;
    }
    ++position;
  }
  inputPosition = position;
  return rowMask;
}

static void FlushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBlock, 1, outputLength, stdout);
    outputLength = 0;
  }
}

static void AppendText(const char *text, size_t length) {
  if (outputLength + length > sizeof(outputBlock)) {
    FlushOutput();
  }
  std::memcpy(outputBlock + outputLength, text, length);
  outputLength += length;
}

static int WriteNumber(char *target, int value) {
  char digits[12];
  int length = 0;
  do {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  for (int index = 0; index < length; ++index) {
    target[index] = digits[length - 1 - index];
  }
  return length;
}

static void BuildTable(WidthTable &table, int width) {
  const int rowCount = 1 << width;
  const int rowMask = rowCount - 1;
  table.width = width;
  table.rowCount = rowCount;
  table.rowMask = rowMask;
  table.stateCount = rowCount * rowCount;
  table.atLeastOne.assign(rowCount, 0);
  table.atLeastTwo.assign(rowCount, 0);
  table.atLeastThree.assign(rowCount, 0);
  std::vector<uint8_t> windowCount(static_cast<size_t>(rowCount) * width);
  for (int row = 0; row < rowCount; ++row) {
    int oneMask = 0;
    int twoMask = 0;
    int threeMask = 0;
    for (int column = 0; column < width; ++column) {
      const int left = column > 0 ? column - 1 : 0;
      const int right = column + 1 < width ? column + 1 : width - 1;
      const int total = ((row >> left) & 1) + ((row >> column) & 1) +
                        ((row >> right) & 1);
      windowCount[static_cast<size_t>(row) * width + column] =
          static_cast<uint8_t>(total);
      if (total >= 1) oneMask |= 1 << column;
      if (total >= 2) twoMask |= 1 << column;
      if (total >= 3) threeMask |= 1 << column;
    }
    table.atLeastOne[row] = static_cast<uint8_t>(oneMask);
    table.atLeastTwo[row] = static_cast<uint8_t>(twoMask);
    table.atLeastThree[row] = static_cast<uint8_t>(threeMask);
  }
  const size_t pairCount = static_cast<size_t>(rowCount) * rowCount;
  std::vector<uint32_t> pairCode(pairCount, 0);
  for (int upper = 0; upper < rowCount; ++upper) {
    const uint8_t *upperCounts =
        &windowCount[static_cast<size_t>(upper) * width];
    for (int middle = 0; middle < rowCount; ++middle) {
      const uint8_t *middleCounts =
          &windowCount[static_cast<size_t>(middle) * width];
      int fiveMask = 0;
      int fourMask = 0;
      int threeMask = 0;
      int twoMask = 0;
      for (int column = 0; column < width; ++column) {
        const int total =
            static_cast<int>(upperCounts[column]) + middleCounts[column];
        if (total >= 5) {
          fiveMask |= 1 << column;
        } else if (total == 4) {
          fourMask |= 1 << column;
        } else if (total == 3) {
          threeMask |= 1 << column;
        } else if (total == 2) {
          twoMask |= 1 << column;
        }
      }
      pairCode[static_cast<size_t>(upper) * rowCount + middle] =
          static_cast<uint32_t>(fiveMask) |
          (static_cast<uint32_t>(fourMask) << 8) |
          (static_cast<uint32_t>(threeMask) << 16) |
          (static_cast<uint32_t>(twoMask) << 24);
    }
  }
  std::vector<uint32_t> codes(pairCode);
  std::sort(codes.begin(), codes.end());
  codes.erase(std::unique(codes.begin(), codes.end()), codes.end());
  const int classCount = static_cast<int>(codes.size());
  table.classCount = classCount;
  table.classCode = codes;
  table.classOfPair.resize(pairCount);
  for (size_t index = 0; index < pairCount; ++index) {
    table.classOfPair[index] = static_cast<uint16_t>(
        std::lower_bound(codes.begin(), codes.end(), pairCode[index]) -
        codes.begin());
  }
  std::vector<uint32_t> classCounts(static_cast<size_t>(256) * classCount, 0);
  std::vector<int> totals(256, 0);
  for (int classId = 0; classId < classCount; ++classId) {
    const uint32_t code = codes[classId];
    const uint32_t fiveMask = code & 255u;
    const uint32_t fourMask = (code >> 8) & 255u;
    const uint32_t threeMask = (code >> 16) & 255u;
    const uint32_t twoMask = (code >> 24) & 255u;
    for (int lower = 0; lower < rowCount; ++lower) {
      const int filtered = static_cast<int>(
          fiveMask | (fourMask & table.atLeastOne[lower]) |
          (threeMask & table.atLeastTwo[lower]) |
          (twoMask & table.atLeastThree[lower]));
      ++classCounts[static_cast<size_t>(filtered) * classCount + classId];
    }
  }
  for (int filtered = 0; filtered < 256; ++filtered) {
    int total = 0;
    for (int classId = 0; classId < classCount; ++classId) {
      total += static_cast<int>(
          classCounts[static_cast<size_t>(filtered) * classCount + classId]);
    }
    totals[filtered] = total;
  }
  std::vector<uint32_t> sliceStart(257, 0);
  for (int filtered = 0; filtered < 256; ++filtered) {
    sliceStart[filtered + 1] = sliceStart[filtered] + totals[filtered];
  }
  table.lowerInfo.assign(static_cast<size_t>(256) * classCount, 0);
  for (int filtered = 0; filtered < 256; ++filtered) {
    uint32_t start = sliceStart[filtered];
    for (int classId = 0; classId < classCount; ++classId) {
      const uint32_t count =
          classCounts[static_cast<size_t>(filtered) * classCount + classId];
      table.lowerInfo[static_cast<size_t>(filtered) * classCount + classId] =
          (start << 9) | count;
      start += count;
    }
  }
  table.lowerList.resize(sliceStart[256], 0);
  std::vector<uint32_t> cursors(table.lowerInfo.size(), 0);
  for (size_t index = 0; index < cursors.size(); ++index) {
    cursors[index] = table.lowerInfo[index] >> 9;
  }
  for (int classId = 0; classId < classCount; ++classId) {
    const uint32_t code = codes[classId];
    const uint32_t fiveMask = code & 255u;
    const uint32_t fourMask = (code >> 8) & 255u;
    const uint32_t threeMask = (code >> 16) & 255u;
    const uint32_t twoMask = (code >> 24) & 255u;
    for (int lower = 0; lower < rowCount; ++lower) {
      const int filtered = static_cast<int>(
          fiveMask | (fourMask & table.atLeastOne[lower]) |
          (threeMask & table.atLeastTwo[lower]) |
          (twoMask & table.atLeastThree[lower]));
      uint32_t &cursor =
          cursors[static_cast<size_t>(filtered) * classCount + classId];
      table.lowerList[cursor] =
          static_cast<uint16_t>(lower | (bitCounts[lower] << 8));
      ++cursor;
    }
  }
  std::vector<int> firstCounts(rowCount, 0);
  for (int upper = 0; upper < rowCount; ++upper) {
    const int classId = table.classOfPair[upper * rowCount + upper];
    const uint32_t code = codes[classId];
    const uint32_t fiveMask = code & 255u;
    const uint32_t fourMask = (code >> 8) & 255u;
    const uint32_t threeMask = (code >> 16) & 255u;
    const uint32_t twoMask = (code >> 24) & 255u;
    for (int lower = 0; lower < rowCount; ++lower) {
      const int filtered = static_cast<int>(
          fiveMask | (fourMask & table.atLeastOne[lower]) |
          (threeMask & table.atLeastTwo[lower]) |
          (twoMask & table.atLeastThree[lower]));
      ++firstCounts[filtered];
    }
  }
  table.firstStart.assign(rowCount + 1, 0);
  for (int value = 0; value < rowCount; ++value) {
    table.firstStart[value + 1] = table.firstStart[value] + firstCounts[value];
  }
  table.firstState.resize(pairCount);
  std::vector<int> firstCursors(table.firstStart.begin(),
                                table.firstStart.end() - 1);
  for (int upper = 0; upper < rowCount; ++upper) {
    const int classId = table.classOfPair[upper * rowCount + upper];
    const uint32_t code = codes[classId];
    const uint32_t fiveMask = code & 255u;
    const uint32_t fourMask = (code >> 8) & 255u;
    const uint32_t threeMask = (code >> 16) & 255u;
    const uint32_t twoMask = (code >> 24) & 255u;
    const int stateBase = upper << width;
    for (int lower = 0; lower < rowCount; ++lower) {
      const int filtered = static_cast<int>(
          fiveMask | (fourMask & table.atLeastOne[lower]) |
          (threeMask & table.atLeastTwo[lower]) |
          (twoMask & table.atLeastThree[lower]));
      table.firstState[firstCursors[filtered]++] =
          static_cast<uint16_t>(stateBase + lower);
    }
  }
  table.ready = true;
}

static int SolveCase(WidthTable &table, int height,
                     const uint32_t *filteredRows) {
  const int width = table.width;
  const int rowCount = table.rowCount;
  const int rowMask = table.rowMask;
  const int classCount = table.classCount;
  const uint16_t *classOfPair = table.classOfPair.data();
  const uint32_t *classCode = table.classCode.data();
  const uint8_t *atLeastOne = table.atLeastOne.data();
  const uint8_t *atLeastTwo = table.atLeastTwo.data();
  const uint8_t *atLeastThree = table.atLeastThree.data();
  if (height == 1) {
    int bestLow = 1000;
    int bestHigh = -1;
    const uint32_t target = filteredRows[0];
    for (int row = 0; row < rowCount; ++row) {
      const uint32_t code = classCode[classOfPair[row * rowCount + row]];
      const int filtered = static_cast<int>(
          (code & 255u) | ((code >> 8) & 255u & atLeastOne[row]) |
          ((code >> 16) & 255u & atLeastTwo[row]) |
          ((code >> 24) & 255u & atLeastThree[row]));
      if (static_cast<uint32_t>(filtered) != target) continue;
      const int cost = bitCounts[row];
      if (cost < bestLow) bestLow = cost;
      if (cost > bestHigh) bestHigh = cost;
    }
    if (bestHigh < 0) return -1;
    return bestHigh - bestLow;
  }
  uint16_t *currentValues = firstBuffer;
  uint16_t *nextValues = secondBuffer;
  int *currentActive = firstActive;
  int *nextActive = secondActive;
  int currentCount = 0;
  const int firstBegin = table.firstStart[filteredRows[0]];
  const int firstFinish = table.firstStart[filteredRows[0] + 1];
  if (firstBegin == firstFinish) return -1;
  for (int index = firstBegin; index < firstFinish; ++index) {
    const int state = table.firstState[index];
    const int cost = bitCounts[state >> width] + bitCounts[state & rowMask];
    currentValues[state] = static_cast<uint16_t>(cost | (cost << 8));
    currentActive[currentCount++] = state;
  }
  for (int rowIndex = 1; rowIndex <= height - 2; ++rowIndex) {
    const uint32_t target = filteredRows[rowIndex];
    const uint32_t *infoRow =
        table.lowerInfo.data() + static_cast<size_t>(target) * classCount;
    const uint16_t *listBase = table.lowerList.data();
    int nextCount = 0;
    for (int index = 0; index < currentCount; ++index) {
      const int state = currentActive[index];
      const int packed = currentValues[state];
      const int classId = classOfPair[state];
      const uint32_t info = infoRow[classId];
      const uint16_t *lowerPtr = listBase + (info >> 9);
      const int lowerCount = static_cast<int>(info & 511u);
      const int nextBase = (state & rowMask) << width;
      uint16_t *slotBase = nextValues + nextBase;
      const int low = packed & 255;
      const int high = packed >> 8;
      for (int step = 0; step < lowerCount; ++step) {
        const int packedLower = lowerPtr[step];
        const int lower = packedLower & 255;
        const int cost = packedLower >> 8;
        uint16_t *slot = slotBase + lower;
        const int value = *slot;
        const int slotLow = value & 255;
        const int slotHigh = value >> 8;
        const int candidateLow = low + cost;
        const int candidateHigh = high + cost;
        *slot = static_cast<uint16_t>(
            (candidateLow < slotLow ? candidateLow : slotLow) |
            ((candidateHigh > slotHigh ? candidateHigh : slotHigh) << 8));
        if (value == unreachableValue) {
          nextActive[nextCount++] = nextBase + lower;
        }
      }
    }
    for (int index = 0; index < currentCount; ++index) {
      currentValues[currentActive[index]] =
          static_cast<uint16_t>(unreachableValue);
    }
    if (nextCount == 0) return -1;
    uint16_t *valueSwap = currentValues;
    currentValues = nextValues;
    nextValues = valueSwap;
    int *activeSwap = currentActive;
    currentActive = nextActive;
    nextActive = activeSwap;
    currentCount = nextCount;
  }
  int bestLow = 1000;
  int bestHigh = -1;
  const uint32_t target = filteredRows[height - 1];
  for (int index = 0; index < currentCount; ++index) {
    const int state = currentActive[index];
    const uint32_t code = classCode[classOfPair[state]];
    const int lower = state & rowMask;
    const int filtered = static_cast<int>(
        (code & 255u) | ((code >> 8) & 255u & atLeastOne[lower]) |
        ((code >> 16) & 255u & atLeastTwo[lower]) |
        ((code >> 24) & 255u & atLeastThree[lower]));
    if (static_cast<uint32_t>(filtered) != target) continue;
    const int packed = currentValues[state];
    const int low = packed & 255;
    const int high = packed >> 8;
    if (low < bestLow) bestLow = low;
    if (high > bestHigh) bestHigh = high;
  }
  for (int index = 0; index < currentCount; ++index) {
    currentValues[currentActive[index]] =
        static_cast<uint16_t>(unreachableValue);
  }
  if (bestHigh < 0) return -1;
  return bestHigh - bestLow;
}

int main() {
  for (int value = 0; value < 256; ++value) {
    int remaining = value;
    int bits = 0;
    while (remaining > 0) {
      bits += remaining & 1;
      remaining >>= 1;
    }
    bitCounts[value] = static_cast<uint8_t>(bits);
  }
  for (int index = 0; index < (1 << 16); ++index) {
    firstBuffer[index] = static_cast<uint16_t>(unreachableValue);
    secondBuffer[index] = static_cast<uint16_t>(unreachableValue);
  }
  LoadInput();
  uint32_t filteredRows[8];
  int caseNumber = 1;
  for (;;) {
    const int width = ReadInt();
    const int height = ReadInt();
    if (width == 0 && height == 0) break;
    for (int row = 0; row < height; ++row) {
      filteredRows[row] = ReadRow(width);
    }
    int sweepWidth = width;
    int sweepHeight = height;
    if (width > height) {
      uint32_t transposed[8];
      for (int column = 0; column < width; ++column) {
        uint32_t mask = 0;
        for (int row = 0; row < height; ++row) {
          if ((filteredRows[row] >> column) & 1u) mask |= 1u << row;
        }
        transposed[column] = mask;
      }
      for (int column = 0; column < width; ++column) {
        filteredRows[column] = transposed[column];
      }
      sweepWidth = height;
      sweepHeight = width;
    }
    WidthTable &table = widthTables[sweepWidth];
    if (!table.ready) BuildTable(table, sweepWidth);
    const int result = SolveCase(table, sweepHeight, filteredRows);
    char line[32];
    std::memcpy(line, "Case ", 5);
    int length = 5 + WriteNumber(line + 5, caseNumber);
    line[length++] = ':';
    line[length++] = ' ';
    if (result < 0) {
      std::memcpy(line + length, "Impossible\n", 11);
      length += 11;
    } else {
      length += WriteNumber(line + length, result);
      line[length++] = '\n';
    }
    AppendText(line, static_cast<size_t>(length));
    ++caseNumber;
  }
  FlushOutput();
  return 0;
}
