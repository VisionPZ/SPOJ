#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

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

  std::vector<uint64_t> values;
  uint64_t parsedValue = 0;
  while (nextUInt64(inputData, scanPos, parsedValue)) {
    values.push_back(parsedValue);
  }
  while (!values.empty() && values.back() == 0) {
    values.pop_back();
  }

  size_t pairStart = 0;
  if (!values.empty() && values[0] <= (values.size() - 1) / 2 &&
      values.size() == 1 + 2 * values[0]) {
    pairStart = 1;
  } else if (values.size() % 2 == 0) {
    pairStart = 0;
  } else if (!values.empty()) {
    pairStart = 1;
  }
  for (size_t pairPos = pairStart; pairPos + 1 < values.size(); pairPos += 2) {
    uint64_t factorialIndex = values[pairPos];
    uint64_t modulusValue = values[pairPos + 1];
    if (modulusValue <= 1ULL || factorialIndex >= modulusValue) {
      appendUInt64(outputBuffer, 0ULL);
      continue;
    }
    uint64_t productValue = 1ULL;
    for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
      if (productValue <= UINT64_MAX / factor) {
        productValue = (productValue * factor) % modulusValue;
      } else {
        productValue = static_cast<uint64_t>(
            (static_cast<unsigned __int128>(productValue) * factor) %
            modulusValue);
      }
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
