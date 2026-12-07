#include <cstdint>
#include <cstdio>
#include <string>

static const int flushBlockBytes = 1 << 17;

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static bool nextUInt64(const std::string &data, size_t &pos, uint64_t &value) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10ULL + static_cast<uint64_t>(data[pos] - '0');
    pos++;
  }
  return true;
}

static void appendUInt64(std::string &outBuffer, uint64_t value) {
  char digits[24];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  } else {
    while (value > 0) {
      digits[length++] = static_cast<char>('0' + (value % 10ULL));
      value /= 10ULL;
    }
  }
  while (length > 0) {
    outBuffer.push_back(digits[--length]);
  }
  outBuffer.push_back('\n');
  if (static_cast<int>(outBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outBuffer.data(), 1, outBuffer.size(), stdout);
    outBuffer.clear();
  }
}

static uint64_t negatedInverse(uint64_t modulusValue) {
  uint64_t inverse = modulusValue;
  for (int round = 0; round < 6; round++) {
    inverse *= 2ULL - modulusValue * inverse;
  }
  return 0ULL - inverse;
}

static uint64_t montgomeryMultiply(uint64_t leftValue, uint64_t rightValue,
                                   uint64_t modulusValue,
                                   uint64_t inverseNegated) {
  unsigned __int128 accumulator =
      static_cast<unsigned __int128>(leftValue) * rightValue;
  uint64_t wrapFactor = static_cast<uint64_t>(accumulator) * inverseNegated;
  accumulator += static_cast<unsigned __int128>(wrapFactor) * modulusValue;
  uint64_t reduced = static_cast<uint64_t>(accumulator >> 64);
  return reduced >= modulusValue ? reduced - modulusValue : reduced;
}

static uint64_t factorialRemainderForOddModulus(uint64_t factorialIndex,
                                                uint64_t modulusValue) {
  if (factorialIndex < 2ULL) {
    return 1ULL % modulusValue;
  }
  uint64_t inverseNegated = negatedInverse(modulusValue);
  uint64_t oneMontgomery = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(1) << 64) % modulusValue);
  uint64_t productMontgomery = oneMontgomery;
  uint64_t factorMontgomery = oneMontgomery + oneMontgomery;
  if (factorMontgomery >= modulusValue) {
    factorMontgomery -= modulusValue;
  }
  for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
    productMontgomery = montgomeryMultiply(productMontgomery, factorMontgomery,
                                           modulusValue, inverseNegated);
    if (productMontgomery == 0ULL) {
      return 0ULL;
    }
    factorMontgomery += oneMontgomery;
    if (factorMontgomery >= modulusValue) {
      factorMontgomery -= modulusValue;
    }
  }
  return montgomeryMultiply(productMontgomery, 1ULL, modulusValue,
                            inverseNegated);
}

static uint64_t twoPowerRemainder(uint64_t factorialIndex,
                                  uint64_t powerOfTwo) {
  uint64_t lowMask = powerOfTwo - 1ULL;
  uint64_t productValue = 1ULL;
  for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
    productValue = static_cast<uint64_t>(
        (static_cast<unsigned __int128>(productValue) * factor) & lowMask);
    if (productValue == 0ULL) {
      break;
    }
  }
  return productValue;
}

static uint64_t factorialRemainder(uint64_t factorialIndex,
                                   uint64_t modulusValue) {
  if (modulusValue <= 1ULL) {
    return 0ULL;
  }
  if (factorialIndex == 0ULL) {
    return 1ULL % modulusValue;
  }
  if (factorialIndex >= modulusValue) {
    return 0ULL;
  }
  uint64_t oddPart = modulusValue;
  uint64_t powerOfTwo = 1ULL;
  int twoCount = 0;
  while ((oddPart & 1ULL) == 0ULL) {
    oddPart >>= 1;
    powerOfTwo <<= 1;
    twoCount++;
  }
  uint64_t twoRemainder = twoPowerRemainder(factorialIndex, powerOfTwo);
  if (oddPart == 1ULL) {
    return twoRemainder;
  }
  uint64_t oddRemainder =
      factorialIndex >= oddPart
          ? 0ULL
          : factorialRemainderForOddModulus(factorialIndex, oddPart);
  uint64_t halfInverse = (oddPart + 1ULL) / 2ULL;
  uint64_t powerInverse = 1ULL;
  for (int step = 0; step < twoCount; step++) {
    powerInverse = static_cast<uint64_t>(
        (static_cast<unsigned __int128>(powerInverse) * halfInverse) % oddPart);
  }
  uint64_t gap = oddRemainder % oddPart;
  uint64_t shifted = twoRemainder % oddPart;
  gap = (gap + oddPart - shifted) % oddPart;
  uint64_t multiplierValue = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(gap) * powerInverse) % oddPart);
  return twoRemainder + powerOfTwo * multiplierValue;
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes + 64);

  uint64_t declaredCount = 0;
  if (!nextUInt64(inputData, scanPos, declaredCount)) {
    return 0;
  }
  for (uint64_t queryIndex = 0; queryIndex < declaredCount; queryIndex++) {
    uint64_t factorialIndex = 0;
    uint64_t modulusValue = 0;
    if (!nextUInt64(inputData, scanPos, factorialIndex)) {
      break;
    }
    if (!nextUInt64(inputData, scanPos, modulusValue)) {
      break;
    }
    appendUInt64(outputBuffer,
                 factorialRemainder(factorialIndex, modulusValue));
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
