#include <cstdint>
#include <cstdio>
#include <string>

static const size_t flushBlockBytes = 1 << 17;
static const uint64_t highestSignBit = 1ULL << 63;

static std::string readInputBytes() {
  std::string inputData;
  char inputChunk[1 << 16];
  size_t chunkBytes;
  while ((chunkBytes = std::fread(inputChunk, 1, sizeof(inputChunk), stdin)) > 0) {
    inputData.append(inputChunk, chunkBytes);
  }
  return inputData;
}

static bool nextSignedInteger(const std::string &inputData, size_t &scanPos, int64_t &value) {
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

static void appendSignedInteger(std::string &outputBuffer, int64_t value) {
  uint64_t magnitudeValue =
      value < 0 ? 0ULL - static_cast<uint64_t>(value) : static_cast<uint64_t>(value);
  char digits[24];
  int digitCount = 0;
  if (magnitudeValue == 0) {
    digits[digitCount++] = '0';
  } else {
    while (magnitudeValue > 0) {
      digits[digitCount++] =
          static_cast<char>('0' + static_cast<int>(magnitudeValue % 10ULL));
      magnitudeValue /= 10ULL;
    }
  }
  if (value < 0) {
    outputBuffer.push_back('-');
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

static int64_t wrapSignedProduct(int64_t runningValue, int64_t factor) {
  uint64_t productBits =
      static_cast<uint64_t>(runningValue) * static_cast<uint64_t>(factor);
  return productBits >= highestSignBit
             ? static_cast<int64_t>(productBits - highestSignBit) + INT64_MIN
             : static_cast<int64_t>(productBits);
}

struct ModulusPlan {
  uint64_t magnitudeDivisor;
  uint64_t shiftMask;
  uint64_t reciprocal;
  int32_t shiftBits;
  bool powerOfTwo;
};

static ModulusPlan planModulus(uint64_t magnitudeDivisor) {
  ModulusPlan plan{};
  plan.magnitudeDivisor = magnitudeDivisor;
  plan.powerOfTwo = (magnitudeDivisor & (magnitudeDivisor - 1)) == 0;
  if (plan.powerOfTwo) {
    plan.shiftMask = magnitudeDivisor - 1;
    return plan;
  }
  int32_t shiftWidth = 63 - __builtin_clzll(magnitudeDivisor);
  plan.shiftBits = 64 + shiftWidth;
  plan.reciprocal =
      static_cast<uint64_t>((static_cast<unsigned __int128>(1) << plan.shiftBits) /
                            magnitudeDivisor) +
      1;
  return plan;
}

static uint64_t remainderMagnitude(uint64_t magnitude, const ModulusPlan &plan) {
  if (plan.powerOfTwo) {
    return magnitude & plan.shiftMask;
  }
  uint64_t quotient = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(plan.reciprocal) * magnitude) >>
      plan.shiftBits);
  uint64_t remainder = magnitude - quotient * plan.magnitudeDivisor;
  if (remainder >= plan.magnitudeDivisor) {
    remainder -= plan.magnitudeDivisor;
  }
  return remainder;
}

static int64_t remainderOfWrappedProduct(int64_t wrappedProduct,
                                        const ModulusPlan &plan) {
  uint64_t magnitude = wrappedProduct < 0
                           ? 0ULL - static_cast<uint64_t>(wrappedProduct)
                           : static_cast<uint64_t>(wrappedProduct);
  uint64_t remainder = remainderMagnitude(magnitude, plan);
  return wrappedProduct < 0 ? -static_cast<int64_t>(remainder)
                            : static_cast<int64_t>(remainder);
}

static int64_t factorialRemainder(int64_t factorialIndex, int64_t modulusValue) {
  if (factorialIndex <= 0) {
    return 1;
  }
  if (modulusValue == 0) {
    return 0;
  }
  int64_t runningValue = 1;
  if (modulusValue < 0) {
    for (int64_t factor = 1; factor <= factorialIndex; factor++) {
      runningValue = wrapSignedProduct(runningValue, factor) % modulusValue;
      if (runningValue == 0) {
        break;
      }
    }
    return runningValue;
  }
  ModulusPlan plan = planModulus(static_cast<uint64_t>(modulusValue));
  for (int64_t factor = 1; factor <= factorialIndex; factor++) {
    int64_t wrappedProduct = wrapSignedProduct(runningValue, factor);
    runningValue = remainderOfWrappedProduct(wrappedProduct, plan);
    if (runningValue == 0) {
      break;
    }
  }
  return runningValue;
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
      appendSignedInteger(outputBuffer,
                          factorialRemainder(factorialIndex, modulusValue));
    }
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
