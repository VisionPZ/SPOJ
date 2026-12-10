#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>

namespace {

const int maximumQueries = 100;
const int flushBlockBytes = 1 << 17;

char *inputData = nullptr;
long inputLength = 0;
long scanPos = 0;

void loadInput() {
  long capacity = 1 << 13;
  inputData = static_cast<char *>(std::malloc(static_cast<size_t>(capacity)));
  long filled = 0;
  while (true) {
    if (filled == capacity) {
      capacity <<= 1;
      inputData = static_cast<char *>(std::realloc(inputData, static_cast<size_t>(capacity)));
    }
    size_t got = std::fread(inputData + filled, 1, static_cast<size_t>(capacity - filled), stdin);
    if (got == 0) break;
    filled += static_cast<long>(got);
  }
  inputLength = filled;
}

long nextInteger() {
  while (scanPos < inputLength) {
    char symbol = inputData[scanPos];
    if ((symbol >= '0' && symbol <= '9') || symbol == '-') break;
    ++scanPos;
  }
  bool negative = false;
  if (scanPos < inputLength && inputData[scanPos] == '-') {
    negative = true;
    ++scanPos;
  }
  long value = 0;
  while (scanPos < inputLength) {
    char symbol = inputData[scanPos];
    if (symbol < '0' || symbol > '9') break;
    value = value * 10 + (symbol - '0');
    ++scanPos;
  }
  return negative ? -value : value;
}

int integerSqrt(long long value) {
  int low = 0;
  int high = 46341;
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

char outputBuffer[flushBlockBytes];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void appendInteger(long long value) {
  char digits[24];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  } else {
    while (value > 0) {
      digits[length++] = static_cast<char>('0' + static_cast<int>(value % 10));
      value /= 10;
    }
  }
  while (length > 0) {
    outputBuffer[outputLength++] = digits[--length];
    if (outputLength == flushBlockBytes) flushOutput();
  }
  outputBuffer[outputLength++] = '\n';
  if (outputLength == flushBlockBytes) flushOutput();
}

}

int main() {
  loadInput();
  int testCount = static_cast<int>(nextInteger());
  if (testCount < 0) testCount = 0;
  if (testCount > maximumQueries) testCount = maximumQueries;

  static int lowerMinusOneValues[maximumQueries];
  static int upperValues[maximumQueries];
  static long long answers[maximumQueries];
  static int activeQueries[maximumQueries];

  int activeCount = 0;
  long maxUpper = 0;
  for (int queryIndex = 0; queryIndex < testCount; ++queryIndex) {
    long lower = nextInteger();
    long upper = nextInteger();
    long lowerMinusOne = lower > 0 ? lower - 1 : 0;
    lowerMinusOneValues[queryIndex] = static_cast<int>(lowerMinusOne);
    upperValues[queryIndex] = static_cast<int>(upper);
    answers[queryIndex] = 0;
    if (2LL * lower * lower > upper * upper) continue;
    activeQueries[activeCount++] = queryIndex;
    if (upper > maxUpper) maxUpper = upper;
  }

  for (int orderIndex = 1; orderIndex < activeCount; ++orderIndex) {
    int currentQuery = activeQueries[orderIndex];
    int insertPos = orderIndex - 1;
    while (insertPos >= 0 && upperValues[activeQueries[insertPos]] > upperValues[currentQuery]) {
      activeQueries[insertPos + 1] = activeQueries[insertPos];
      --insertPos;
    }
    activeQueries[insertPos + 1] = currentQuery;
  }

  if (activeCount > 0) {
    int parameterBound = integerSqrt(maxUpper) + 2;
    std::vector<int> smallestFactor(parameterBound + 1, 0);
    for (int value = 2; value <= parameterBound; ++value) {
      if (smallestFactor[value] != 0) continue;
      smallestFactor[value] = value;
      for (int multiple = value * value; multiple <= parameterBound; multiple += value) {
        if (smallestFactor[multiple] == 0) smallestFactor[multiple] = value;
      }
    }

    std::vector<int> blockedAt(parameterBound + 1, 0);
    int currentStamp = 0;
    for (int legParameter = 2; 1LL * legParameter * legParameter + 1 <= maxUpper; ++legParameter) {
      int squareLeg = legParameter * legParameter;
      int otherLimit = integerSqrt(maxUpper - squareLeg);
      if (otherLimit > legParameter - 1) otherLimit = legParameter - 1;
      if (otherLimit < 1) continue;
      ++currentStamp;
      int factorValue = legParameter;
      while (factorValue > 1) {
        int prime = smallestFactor[factorValue];
        if (prime > 2) {
          for (int multiple = prime; multiple <= otherLimit; multiple += prime) {
            blockedAt[multiple] = currentStamp;
          }
        }
        while (factorValue % prime == 0) factorValue /= prime;
      }
      int otherParameter = 1 + (legParameter & 1);
      for (; otherParameter <= otherLimit; otherParameter += 2) {
        if (blockedAt[otherParameter] == currentStamp) continue;
        int hypotenuse = squareLeg + otherParameter * otherParameter;
        int firstLeg = squareLeg - otherParameter * otherParameter;
        int secondLeg = 2 * legParameter * otherParameter;
        int smallLeg = firstLeg < secondLeg ? firstLeg : secondLeg;
        for (int orderIndex = activeCount - 1; orderIndex >= 0; --orderIndex) {
          int queryIndex = activeQueries[orderIndex];
          if (hypotenuse > upperValues[queryIndex]) break;
          int firstMultiple = 1;
          if (lowerMinusOneValues[queryIndex] >= smallLeg) {
            firstMultiple = lowerMinusOneValues[queryIndex] / smallLeg + 1;
          }
          int lastMultiple = upperValues[queryIndex] / hypotenuse;
          if (lastMultiple >= firstMultiple) {
            answers[queryIndex] += lastMultiple - firstMultiple + 1;
          }
        }
      }
    }
  }

  for (int queryIndex = 0; queryIndex < testCount; ++queryIndex) {
    appendInteger(answers[queryIndex]);
  }
  flushOutput();
  return 0;
}
