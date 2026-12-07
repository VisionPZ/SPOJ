#include <cstdint>
#include <cstdio>
#include <string>

static const size_t flushBlockBytes = 1 << 17;

static std::string readInputBytes() {
  std::string inputData;
  char inputChunk[1 << 16];
  size_t chunkBytes;
  while ((chunkBytes = std::fread(inputChunk, 1, sizeof(inputChunk), stdin)) > 0) {
    inputData.append(inputChunk, chunkBytes);
  }
  return inputData;
}

static bool nextSignedInteger(const std::string &inputData, size_t &scanPos,
                              int64_t &value) {
  while (scanPos < inputData.size() && inputData[scanPos] != '-' &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    scanPos++;
  }
  if (scanPos >= inputData.size()) {
    return false;
  }
  bool negativeValue = false;
  if (inputData[scanPos] == '-') {
    negativeValue = true;
    scanPos++;
  }
  uint64_t magnitudeValue = 0;
  while (scanPos < inputData.size() && inputData[scanPos] >= '0' &&
         inputData[scanPos] <= '9') {
    magnitudeValue =
        magnitudeValue * 10ULL + static_cast<uint64_t>(inputData[scanPos] - '0');
    scanPos++;
  }
  value = negativeValue ? -static_cast<int64_t>(magnitudeValue)
                        : static_cast<int64_t>(magnitudeValue);
  return true;
}

static void appendUnsignedInteger(std::string &outputBuffer, uint64_t value) {
  char digits[24];
  int digitCount = 0;
  if (value == 0ULL) {
    digits[digitCount++] = '0';
  } else {
    while (value > 0ULL) {
      digits[digitCount++] =
          static_cast<char>('0' + static_cast<int>(value % 10ULL));
      value /= 10ULL;
    }
  }
  while (digitCount > 0) {
    outputBuffer.push_back(digits[--digitCount]);
  }
  outputBuffer.push_back('\n');
  if (outputBuffer.size() >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static uint64_t negatedOddInverse(uint64_t oddModulus) {
  uint64_t inverse = oddModulus;
  for (int round = 0; round < 6; round++) {
    inverse *= 2ULL - oddModulus * inverse;
  }
  return 0ULL - inverse;
}

static uint64_t montgomeryMultiply(uint64_t leftVal, uint64_t rightVal,
                                   uint64_t oddModulus,
                                   uint64_t inverseNegated) {
  unsigned __int128 product = static_cast<unsigned __int128>(leftVal) * rightVal;
  uint64_t lowPart = static_cast<uint64_t>(product);
  uint64_t wrapFactor = lowPart * inverseNegated;
  unsigned __int128 cancelProduct =
      static_cast<unsigned __int128>(wrapFactor) * oddModulus;
  uint64_t reduced = static_cast<uint64_t>(product >> 64) +
                     static_cast<uint64_t>(cancelProduct >> 64) +
                     (lowPart != 0ULL ? 1ULL : 0ULL);
  return reduced >= oddModulus ? reduced - oddModulus : reduced;
}

static uint64_t oddFactorialRemainder(uint64_t limitIndex, uint64_t oddModulus) {
  if (limitIndex <= 1ULL) {
    return 1ULL;
  }
  uint64_t inverseNegated = negatedOddInverse(oddModulus);
  uint64_t oneMont =
      static_cast<uint64_t>((static_cast<unsigned __int128>(1) << 64) % oddModulus);
  uint64_t runningMont = oneMont;
  uint64_t factorMont = oneMont + oneMont;
  if (factorMont >= oddModulus) {
    factorMont -= oddModulus;
  }
  for (uint64_t factor = 2ULL; factor <= limitIndex; factor++) {
    runningMont =
        montgomeryMultiply(runningMont, factorMont, oddModulus, inverseNegated);
    if (runningMont == 0ULL) {
      return 0ULL;
    }
    factorMont += oneMont;
    if (factorMont >= oddModulus) {
      factorMont -= oddModulus;
    }
  }
  return montgomeryMultiply(runningMont, 1ULL, oddModulus, inverseNegated);
}

static uint64_t twoPowerRemainder(uint64_t limitIndex, uint64_t powerOfTwo) {
  uint64_t lowMask = powerOfTwo - 1ULL;
  uint64_t productValue = 1ULL;
  for (uint64_t factor = 2ULL; factor <= limitIndex; factor++) {
    productValue = (productValue * factor) & lowMask;
    if (productValue == 0ULL) {
      break;
    }
  }
  return productValue;
}

static uint64_t factorialRemainder(int64_t factorialIndex, int64_t modulusValue) {
  if (modulusValue <= 0) {
    return 0ULL;
  }
  if (factorialIndex <= 0) {
    return 1ULL;
  }
  uint64_t limitIndex = static_cast<uint64_t>(factorialIndex);
  uint64_t divisor = static_cast<uint64_t>(modulusValue);
  if (divisor == 1ULL || limitIndex >= divisor) {
    return 0ULL;
  }
  uint64_t oddPart = divisor;
  uint64_t powerOfTwo = 1ULL;
  int twoCount = 0;
  while ((oddPart & 1ULL) == 0ULL) {
    oddPart >>= 1;
    powerOfTwo <<= 1;
    twoCount++;
  }
  if (twoCount == 0) {
    return oddFactorialRemainder(limitIndex, oddPart);
  }
  uint64_t evenRemainder = twoPowerRemainder(limitIndex, powerOfTwo);
  if (oddPart == 1ULL) {
    return evenRemainder;
  }
  uint64_t oddRemainder =
      (limitIndex >= oddPart) ? 0ULL : oddFactorialRemainder(limitIndex, oddPart);
  uint64_t halfInverse = (oddPart + 1ULL) >> 1;
  uint64_t powerInverse = 1ULL;
  uint64_t baseValue = halfInverse;
  int exponent = twoCount;
  while (exponent > 0) {
    if (exponent & 1) {
      powerInverse = static_cast<uint64_t>(
          (static_cast<unsigned __int128>(powerInverse) * baseValue) % oddPart);
    }
    baseValue = static_cast<uint64_t>(
        (static_cast<unsigned __int128>(baseValue) * baseValue) % oddPart);
    exponent >>= 1;
  }
  uint64_t reducedEven = evenRemainder % oddPart;
  uint64_t difference =
      (oddRemainder >= reducedEven) ? (oddRemainder - reducedEven)
                                   : (oddPart - (reducedEven - oddRemainder));
  uint64_t multiplier = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(difference) * powerInverse) % oddPart);
  return evenRemainder + powerOfTwo * multiplier;
}

int main() {
  std::string inputData = readInputBytes();
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes + 32);
  size_t scanPos = 0;
  int64_t queryCount = 0;
  int64_t factorialIndex = 0;
  int64_t modulusValue = 0;
  while (nextSignedInteger(inputData, scanPos, queryCount)) {
    for (int64_t queryIndex = 0; queryIndex < queryCount; queryIndex++) {
      if (!nextSignedInteger(inputData, scanPos, factorialIndex)) {
        break;
      }
      if (!nextSignedInteger(inputData, scanPos, modulusValue)) {
        break;
      }
      appendUnsignedInteger(outputBuffer,
                            factorialRemainder(factorialIndex, modulusValue));
    }
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
