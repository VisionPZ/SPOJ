#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstdlib>

namespace {

constexpr size_t outputBlockBytes = 1u << 17;

char *inputData = nullptr;
size_t inputBytes = 0;
size_t inputCapacity = 0;
size_t scanPosition = 0;

char outputBlock[outputBlockBytes];
size_t outputLength = 0;

void loadInput() {
  inputCapacity = 1u << 16;
  inputData = static_cast<char *>(std::malloc(inputCapacity));
  while (true) {
    if (inputBytes == inputCapacity) {
      inputCapacity <<= 1;
      inputData = static_cast<char *>(std::realloc(inputData, inputCapacity));
    }
    size_t received =
        std::fread(inputData + inputBytes, 1, inputCapacity - inputBytes, stdin);
    inputBytes += received;
    if (received == 0) {
      break;
    }
  }
}

uint64_t nextInteger() {
  while (scanPosition < inputBytes &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
    ++scanPosition;
  }
  uint64_t value = 0;
  while (scanPosition < inputBytes && inputData[scanPosition] >= '0' &&
         inputData[scanPosition] <= '9') {
    value = value * 10 + static_cast<uint64_t>(inputData[scanPosition] - '0');
    ++scanPosition;
  }
  return value;
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBlock, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void appendNumber(uint64_t value) {
  if (outputLength + 24 > outputBlockBytes) {
    flushOutput();
  }
  char digits[24];
  int digitCount = 0;
  do {
    digits[digitCount] = static_cast<char>('0' + value % 10);
    ++digitCount;
    value /= 10;
  } while (value != 0);
  while (digitCount > 0) {
    --digitCount;
    outputBlock[outputLength] = digits[digitCount];
    ++outputLength;
  }
  outputBlock[outputLength] = '\n';
  ++outputLength;
}

uint64_t multiplyModulo(uint64_t leftValue, uint64_t rightValue,
                        uint64_t modulus) {
  return static_cast<uint64_t>(
      static_cast<unsigned __int128>(leftValue) * rightValue % modulus);
}

uint64_t powerModulo(uint64_t baseValue, uint64_t exponent, uint64_t modulus) {
  uint64_t result = 1;
  uint64_t current = baseValue % modulus;
  while (exponent != 0) {
    if ((exponent & 1) != 0) {
      result = multiplyModulo(result, current, modulus);
    }
    current = multiplyModulo(current, current, modulus);
    exponent >>= 1;
  }
  return result;
}

bool isPrime(uint64_t candidate) {
  static const uint64_t smallPrimes[12] = {2,  3,  5,  7,  11, 13,
                                           17, 19, 23, 29, 31, 37};
  for (uint64_t primeValue : smallPrimes) {
    if (candidate == primeValue) {
      return true;
    }
    if (candidate % primeValue == 0) {
      return false;
    }
  }
  uint64_t oddPart = candidate - 1;
  int powerOfTwo = 0;
  while ((oddPart & 1) == 0) {
    oddPart >>= 1;
    ++powerOfTwo;
  }
  static const uint64_t witnessValues[7] = {2,       325,     9375,   28178,
                                            450775,  9780504, 1795265022};
  for (uint64_t witness : witnessValues) {
    if (witness % candidate == 0) {
      continue;
    }
    uint64_t observed = powerModulo(witness, oddPart, candidate);
    if (observed == 1 || observed == candidate - 1) {
      continue;
    }
    bool composite = true;
    for (int round = 1; round < powerOfTwo; ++round) {
      observed = multiplyModulo(observed, observed, candidate);
      if (observed == candidate - 1) {
        composite = false;
        break;
      }
    }
    if (composite) {
      return false;
    }
  }
  return true;
}

uint64_t smallestAnswer(uint64_t threshold) {
  if (threshold == 0) {
    return 1;
  }
  uint64_t candidate = threshold + 2;
  if ((candidate & 1) == 0) {
    ++candidate;
  }
  while (!isPrime(candidate)) {
    candidate += 2;
  }
  return candidate;
}

}

int main() {
  loadInput();
  uint64_t testCount = nextInteger();
  for (uint64_t index = 0; index < testCount; ++index) {
    appendNumber(smallestAnswer(nextInteger()));
  }
  flushOutput();
  return 0;
}
