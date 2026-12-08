#include <cstdint>
#include <cstdio>
#include <string>

static const int flushBlockBytes = 1 << 17;
static const uint64_t highestSignBit = 1ULL << 63;

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static bool nextSignedInteger(const std::string &data, size_t &pos, int64_t &value) {
  while (pos < data.size() && data[pos] != '-' &&
         (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  bool negative = false;
  if (data[pos] == '-') {
    negative = true;
    pos++;
  }
  uint64_t magnitude = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    magnitude = magnitude * 10ULL + static_cast<uint64_t>(data[pos] - '0');
    pos++;
  }
  value = negative ? -static_cast<int64_t>(magnitude)
                   : static_cast<int64_t>(magnitude);
  return true;
}

static void appendSignedInteger(std::string &outBuffer, int64_t value) {
  uint64_t magnitude =
      value < 0 ? 0ULL - static_cast<uint64_t>(value) : static_cast<uint64_t>(value);
  char digits[24];
  int digitCount = 0;
  if (magnitude == 0) {
    digits[digitCount++] = '0';
  } else {
    while (magnitude > 0) {
      digits[digitCount++] = static_cast<char>('0' + static_cast<int>(magnitude % 10ULL));
      magnitude /= 10ULL;
    }
  }
  if (value < 0) {
    outBuffer.push_back('-');
  }
  while (digitCount > 0) {
    outBuffer.push_back(digits[--digitCount]);
  }
  outBuffer.push_back('\n');
  if (static_cast<int>(outBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outBuffer.data(), 1, outBuffer.size(), stdout);
    outBuffer.clear();
  }
}

static int64_t wrapSignedProduct(int64_t runningValue, int64_t factor) {
  uint64_t productBits =
      static_cast<uint64_t>(runningValue) * static_cast<uint64_t>(factor);
  if (productBits >= highestSignBit) {
    return static_cast<int64_t>(productBits - highestSignBit) + INT64_MIN;
  }
  return static_cast<int64_t>(productBits);
}

static int64_t factorialRemainder(int64_t factorialIndex, int64_t modulusValue) {
  if (factorialIndex <= 0) {
    return 1;
  }
  if (modulusValue == 0) {
    return 0;
  }
  int64_t runningValue = 1;
  for (int64_t factor = 1; factor <= factorialIndex; factor++) {
    runningValue = wrapSignedProduct(runningValue, factor) % modulusValue;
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
