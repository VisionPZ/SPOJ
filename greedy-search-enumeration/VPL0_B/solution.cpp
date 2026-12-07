#pragma GCC optimize("O3")
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

namespace {

const int writeBlockBytes = 1 << 18;
const int largestReserve = 1 << 20;
const long long smallestStemUnit = 1;

char *inputData = nullptr;
int inputLength = 0;
int scanPos = 0;

char outputData[writeBlockBytes];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputData, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void putByte(char value) {
  if (outputLength == writeBlockBytes) {
    flushOutput();
  }
  outputData[outputLength] = value;
  ++outputLength;
}

void putText(const char *text) {
  while (*text != '\0') {
    putByte(*text);
    ++text;
  }
}

void putNumber(long long value) {
  char digits[24];
  int digitTotal = 0;
  if (value == 0) {
    putByte('0');
    return;
  }
  bool negative = value < 0;
  unsigned long long magnitude = negative
      ? static_cast<unsigned long long>(-(value + 1)) + 1ULL
      : static_cast<unsigned long long>(value);
  while (magnitude > 0) {
    digits[digitTotal] = static_cast<char>('0' + static_cast<int>(magnitude % 10ULL));
    magnitude /= 10ULL;
    ++digitTotal;
  }
  if (negative) {
    putByte('-');
  }
  while (digitTotal > 0) {
    --digitTotal;
    putByte(digits[digitTotal]);
  }
}

int countDigits(long long value) {
  int digitTotal = 1;
  while (value >= 10) {
    value /= 10;
    ++digitTotal;
  }
  return digitTotal;
}

void readAllInput() {
  int capacity = largestReserve;
  inputData = static_cast<char *>(std::malloc(static_cast<size_t>(capacity)));
  inputLength = 0;
  for (;;) {
    if (inputLength == capacity) {
      capacity *= 2;
      char *grown = static_cast<char *>(std::realloc(inputData, static_cast<size_t>(capacity)));
      if (grown == nullptr) {
        break;
      }
      inputData = grown;
    }
    size_t readCount = std::fread(inputData + inputLength, 1,
                                  static_cast<size_t>(capacity - inputLength), stdin);
    if (readCount == 0) {
      break;
    }
    inputLength += static_cast<int>(readCount);
  }
}

long long nextInteger() {
  while (scanPos < inputLength) {
    char current = inputData[scanPos];
    if (current == '-' || (current >= '0' && current <= '9')) {
      break;
    }
    ++scanPos;
  }
  bool negative = false;
  if (scanPos < inputLength && inputData[scanPos] == '-') {
    negative = true;
    ++scanPos;
  }
  long long value = 0;
  while (scanPos < inputLength) {
    char current = inputData[scanPos];
    if (current < '0' || current > '9') {
      break;
    }
    value = value * 10 + (current - '0');
    ++scanPos;
  }
  return negative ? -value : value;
}

}

int main() {
  readAllInput();
  if (inputLength == 0) {
    return 0;
  }
  scanPos = 0;
  long long caseTotal = nextInteger();
  if (caseTotal <= 0) {
    return 0;
  }
  std::vector<long long> values;
  values.reserve(10000);
  for (long long caseIndex = 1; caseIndex <= caseTotal; ++caseIndex) {
    long long valueTotal = nextInteger();
    long long stemUnit = nextInteger();
    if (stemUnit < smallestStemUnit) {
      stemUnit = smallestStemUnit;
    }
    values.clear();
    for (long long valueIndex = 0; valueIndex < valueTotal; ++valueIndex) {
      values.push_back(nextInteger());
    }
    putText("Scenario #");
    putNumber(caseIndex);
    putByte(':');
    putByte('\n');
    if (!values.empty()) {
      std::sort(values.begin(), values.end());
      long long largestStem = values.back() / stemUnit;
      int stemWidth = countDigits(largestStem);
      size_t position = 0;
      while (position < values.size()) {
        long long stem = values[position] / stemUnit;
        long long stemBase = stem * stemUnit;
        long long stemCeiling = stemBase + stemUnit;
        size_t runEnd = position;
        while (runEnd < values.size() && values[runEnd] < stemCeiling) {
          ++runEnd;
        }
        for (int pad = countDigits(stem); pad < stemWidth; ++pad) {
          putByte(' ');
        }
        putNumber(stem);
        putByte(' ');
        putByte('|');
        putByte(' ');
        for (size_t leafIndex = position; leafIndex < runEnd; ++leafIndex) {
          if (leafIndex > position) {
            putByte(' ');
          }
          putNumber(values[leafIndex] - stemBase);
        }
        putByte('\n');
        position = runEnd;
      }
    }
    putByte('\n');
  }
  flushOutput();
  return 0;
}
