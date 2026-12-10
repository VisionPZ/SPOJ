#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdint>
#include <cstdlib>

namespace {

const size_t readChunk = 1u << 16;
const size_t writeBlock = 1u << 17;

char* inputData = nullptr;
size_t inputLength = 0;
size_t scanPos = 0;
char outputData[writeBlock];
size_t outputUsed = 0;

void loadInput() {
  size_t capacity = 1u << 20;
  inputData = static_cast<char*>(std::malloc(capacity));
  size_t used = 0;
  for (;;) {
    if (used + readChunk + 1 > capacity) {
      capacity *= 2;
      inputData = static_cast<char*>(std::realloc(inputData, capacity));
    }
    size_t got = std::fread(inputData + used, 1, readChunk, stdin);
    used += got;
    if (got < readChunk) {
      break;
    }
  }
  inputData[used] = '\0';
  inputLength = used;
}

bool readNumber(uint64_t& value) {
  size_t position = scanPos;
  while (position < inputLength &&
         (inputData[position] < '0' || inputData[position] > '9')) {
    ++position;
  }
  if (position >= inputLength) {
    scanPos = position;
    return false;
  }
  uint64_t parsedValue = 0;
  while (position < inputLength &&
         inputData[position] >= '0' && inputData[position] <= '9') {
    parsedValue = parsedValue * 10 +
                  static_cast<uint64_t>(inputData[position] - '0');
    ++position;
  }
  scanPos = position;
  value = parsedValue;
  return true;
}

void flushOutput() {
  if (outputUsed != 0) {
    std::fwrite(outputData, 1, outputUsed, stdout);
    outputUsed = 0;
  }
}

void appendNumber(uint64_t value) {
  if (outputUsed + 24 > writeBlock) {
    flushOutput();
  }
  char digits[24];
  size_t digitCount = 0;
  uint32_t highPart = 0;
  if (value >= 1000000000ull) {
    highPart = static_cast<uint32_t>(value / 1000000000ull);
    uint32_t lowPart = static_cast<uint32_t>(value % 1000000000ull);
    for (int slot = 0; slot < 9; ++slot) {
      digits[digitCount++] = static_cast<char>('0' + lowPart % 10);
      lowPart /= 10;
    }
  } else {
    highPart = static_cast<uint32_t>(value);
  }
  while (highPart != 0) {
    digits[digitCount++] = static_cast<char>('0' + highPart % 10);
    highPart /= 10;
  }
  if (digitCount == 0) {
    digits[digitCount++] = '0';
  }
  while (digitCount != 0) {
    outputData[outputUsed++] = digits[--digitCount];
  }
  outputData[outputUsed++] = '\n';
}

uint32_t gcdValues(uint32_t firstValue, uint32_t secondValue) {
  while (secondValue != 0) {
    uint32_t remainder = firstValue % secondValue;
    firstValue = secondValue;
    secondValue = remainder;
  }
  return firstValue;
}

uint32_t periodCount(uint32_t limit, uint32_t divisorFirst,
                     uint32_t divisorSecond, uint32_t commonMultiple) {
  return limit / divisorFirst + limit / divisorSecond - limit / commonMultiple;
}

uint32_t rankValue(uint32_t wantedRank, uint32_t divisorFirst,
                   uint32_t divisorSecond, uint32_t commonMultiple) {
  uint32_t lowValue = 1;
  uint32_t highValue = commonMultiple;
  while (lowValue < highValue) {
    uint32_t middleValue = lowValue + (highValue - lowValue) / 2;
    if (periodCount(middleValue, divisorFirst, divisorSecond,
                    commonMultiple) >= wantedRank) {
      highValue = middleValue;
    } else {
      lowValue = middleValue + 1;
    }
  }
  return lowValue;
}

}

int main() {
  loadInput();
  uint64_t caseCount = 0;
  if (!readNumber(caseCount) || caseCount == 0) {
    return 0;
  }
  uint64_t divisorFirst = 1;
  uint64_t divisorSecond = 1;
  uint64_t targetIndex = 1;
  for (uint64_t caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    uint64_t nextValue = 0;
    if (readNumber(nextValue)) {
      divisorFirst = nextValue;
    }
    if (readNumber(nextValue)) {
      divisorSecond = nextValue;
    }
    if (readNumber(nextValue)) {
      targetIndex = nextValue;
    }
    if (divisorFirst == 0) {
      divisorFirst = 1;
    } else if (divisorFirst > 10000) {
      divisorFirst = 10000;
    }
    if (divisorSecond == 0) {
      divisorSecond = 1;
    } else if (divisorSecond > 10000) {
      divisorSecond = 10000;
    }
    if (targetIndex == 0) {
      targetIndex = 1;
    }
    uint32_t firstValue = static_cast<uint32_t>(divisorFirst);
    uint32_t secondValue = static_cast<uint32_t>(divisorSecond);
    uint32_t commonMultiple =
        firstValue / gcdValues(firstValue, secondValue) * secondValue;
    uint32_t insidePeriod =
        commonMultiple / firstValue + commonMultiple / secondValue - 1;
    uint64_t wholeBlocks = (targetIndex - 1) / insidePeriod;
    uint32_t wantedRank =
        static_cast<uint32_t>((targetIndex - 1) % insidePeriod) + 1;
    uint64_t answer = wholeBlocks * commonMultiple;
    if (wantedRank == 1) {
      answer += firstValue < secondValue ? firstValue : secondValue;
    } else {
      answer += rankValue(wantedRank, firstValue, secondValue, commonMultiple);
    }
    appendNumber(answer);
  }
  flushOutput();
  return 0;
}
