#include <cstddef>
#include <cstdio>
#include <string>

static const std::size_t inputChunkBytes = 65536;
static const std::size_t flushBlockBytes = 1 << 17;
static const int digitZeroCode = 48;

static long long powersOfTen[19];
static char outputBuffer[1 << 17];
static std::size_t outputLength = 0;

bool readNextValue(const std::string &inputData, std::size_t &scanPos, long long &value) {
  while (scanPos < inputData.size() &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  if (scanPos >= inputData.size()) {
    return false;
  }
  value = 0;
  while (scanPos < inputData.size() &&
         inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + static_cast<long long>(inputData[scanPos] - '0');
    ++scanPos;
  }
  return true;
}

void countThrough(long long limit, long long counts[10]) {
  for (int digit = 0; digit < 10; ++digit) {
    counts[digit] = 0;
  }
  if (limit < 1) {
    return;
  }
  int boundDigits[20];
  int digitCount = 0;
  long long remaining = limit;
  while (remaining > 0) {
    boundDigits[digitCount] = static_cast<int>(remaining % 10);
    ++digitCount;
    remaining /= 10;
  }
  for (int length = 1; length < digitCount; ++length) {
    for (int digit = 1; digit <= 9; ++digit) {
      counts[digit] += powersOfTen[length - 1];
    }
    if (length >= 2) {
      long long extra = static_cast<long long>(length - 1) * 9LL * powersOfTen[length - 2];
      for (int digit = 0; digit <= 9; ++digit) {
        counts[digit] += extra;
      }
    }
  }
  for (int position = 0; position < digitCount; ++position) {
    int remainingPositions = digitCount - position - 1;
    int currentDigit = boundDigits[digitCount - 1 - position];
    int smallestDigit = (position == 0) ? 1 : 0;
    for (int smallerDigit = smallestDigit; smallerDigit < currentDigit; ++smallerDigit) {
      counts[smallerDigit] += powersOfTen[remainingPositions];
      if (remainingPositions >= 1) {
        long long extra = static_cast<long long>(remainingPositions) *
                          powersOfTen[remainingPositions - 1];
        for (int digit = 0; digit <= 9; ++digit) {
          counts[digit] += extra;
        }
      }
    }
    long long suffixValue = limit % powersOfTen[remainingPositions];
    counts[currentDigit] += suffixValue + 1;
  }
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void appendByte(char character) {
  if (flushBlockBytes - outputLength < 32) {
    flushOutput();
  }
  outputBuffer[outputLength] = character;
  ++outputLength;
}

void appendNumber(long long value) {
  if (value == 0) {
    appendByte('0');
    return;
  }
  char digitBuffer[24];
  int digitCount = 0;
  long long remaining = value;
  while (remaining > 0) {
    digitBuffer[digitCount] = static_cast<char>(digitZeroCode + static_cast<int>(remaining % 10));
    ++digitCount;
    remaining /= 10;
  }
  while (digitCount > 0) {
    --digitCount;
    appendByte(digitBuffer[digitCount]);
  }
}

int main() {
  std::string inputData;
  static char inputChunk[65536];
  while (true) {
    std::size_t readCount = std::fread(inputChunk, 1, inputChunkBytes, stdin);
    if (readCount == 0) {
      break;
    }
    inputData.append(inputChunk, readCount);
  }
  powersOfTen[0] = 1;
  for (int exponent = 1; exponent < 19; ++exponent) {
    powersOfTen[exponent] = powersOfTen[exponent - 1] * 10LL;
  }
  std::size_t scanPos = 0;
  long long lowerBound = 0;
  long long upperBound = 0;
  while (readNextValue(inputData, scanPos, lowerBound)) {
    if (!readNextValue(inputData, scanPos, upperBound)) {
      break;
    }
    if (lowerBound == 0 && upperBound == 0) {
      break;
    }
    long long firstEndpoint = lowerBound;
    long long secondEndpoint = upperBound;
    if (firstEndpoint > secondEndpoint) {
      long long swapValue = firstEndpoint;
      firstEndpoint = secondEndpoint;
      secondEndpoint = swapValue;
    }
    long long beforeFirst[10];
    long long throughSecond[10];
    countThrough(firstEndpoint - 1, beforeFirst);
    countThrough(secondEndpoint, throughSecond);
    for (int digit = 0; digit < 10; ++digit) {
      if (digit > 0) {
        appendByte(' ');
      }
      appendNumber(throughSecond[digit] - beforeFirst[digit]);
    }
    appendByte('\n');
  }
  flushOutput();
  return 0;
}
