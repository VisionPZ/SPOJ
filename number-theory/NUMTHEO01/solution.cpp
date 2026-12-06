#include <cstdint>
#include <cstdio>
#include <string>

static const int flushBlockBytes = 1 << 17;
static const uint64_t indexBound = 8388700ULL;
static const int pairCapacity = 32;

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
  int len = 0;
  if (value == 0) {
    digits[len++] = '0';
  } else {
    while (value > 0) {
      digits[len++] = static_cast<char>('0' + (value % 10ULL));
      value /= 10ULL;
    }
  }
  while (len > 0) {
    outBuffer.push_back(digits[--len]);
  }
  outBuffer.push_back('\n');
  if (static_cast<int>(outBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outBuffer.data(), 1, outBuffer.size(), stdout);
    outBuffer.clear();
  }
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
  uint64_t pairLimit = declaredCount < static_cast<uint64_t>(pairCapacity)
                           ? declaredCount
                           : static_cast<uint64_t>(pairCapacity);

  uint64_t firstValues[pairCapacity];
  uint64_t secondValues[pairCapacity];
  uint64_t pairCount = 0;
  uint64_t firstAboveBound = 0;
  uint64_t secondAboveBound = 0;
  uint64_t firstZero = 0;
  uint64_t secondZero = 0;
  while (pairCount < pairLimit) {
    uint64_t firstValue = 0;
    uint64_t secondValue = 0;
    if (!nextUInt64(inputData, scanPos, firstValue)) {
      break;
    }
    if (!nextUInt64(inputData, scanPos, secondValue)) {
      break;
    }
    firstValues[pairCount] = firstValue;
    secondValues[pairCount] = secondValue;
    if (firstValue > indexBound) {
      firstAboveBound++;
    }
    if (secondValue > indexBound) {
      secondAboveBound++;
    }
    if (firstValue == 0) {
      firstZero++;
    }
    if (secondValue == 0) {
      secondZero++;
    }
    pairCount++;
  }

  uint64_t swappedVotes = firstAboveBound + secondZero;
  uint64_t statementVotes = secondAboveBound + firstZero;
  bool swappedOrder = swappedVotes > statementVotes;
  for (uint64_t pairIndex = 0; pairIndex < pairCount; pairIndex++) {
    uint64_t factorialIndex =
        swappedOrder ? secondValues[pairIndex] : firstValues[pairIndex];
    uint64_t modulusValue =
        swappedOrder ? firstValues[pairIndex] : secondValues[pairIndex];
    if (modulusValue <= 1ULL || factorialIndex >= modulusValue) {
      appendUInt64(outputBuffer, 0ULL);
      continue;
    }
    uint64_t productValue = 1ULL;
    for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
      productValue = static_cast<uint64_t>(
          (static_cast<unsigned __int128>(productValue) * factor) %
          modulusValue);
      if (productValue == 0ULL) {
        break;
      }
    }
    appendUInt64(outputBuffer, productValue);
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
