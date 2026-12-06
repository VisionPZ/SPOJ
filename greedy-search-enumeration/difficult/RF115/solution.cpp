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

static bool nextInt64(const std::string &data, size_t &pos, long long &value) {
  while (pos < data.size() && data[pos] != '-' && (data[pos] < '0' || data[pos] > '9')) {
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
  unsigned long long acc = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    acc = acc * 10ULL + static_cast<unsigned long long>(data[pos] - '0');
    pos++;
  }
  value = negative ? -static_cast<long long>(acc) : static_cast<long long>(acc);
  return true;
}

static void appendBytes(std::string &outputBuffer, const char *text, size_t len) {
  outputBuffer.append(text, len);
  if (static_cast<int>(outputBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void appendChar(std::string &outputBuffer, char ch) {
  outputBuffer.push_back(ch);
  if (static_cast<int>(outputBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void appendLong(std::string &outputBuffer, long long value) {
  char digits[32];
  int len = 0;
  if (value == 0) {
    digits[len++] = '0';
  } else {
    unsigned long long absVal =
        value < 0 ? static_cast<unsigned long long>(-value)
                  : static_cast<unsigned long long>(value);
    while (absVal > 0) {
      digits[len++] = static_cast<char>('0' + (absVal % 10));
      absVal /= 10;
    }
    if (value < 0) {
      digits[len++] = '-';
    }
  }
  char out[32];
  for (int i = 0; i < len; i++) {
    out[i] = digits[len - 1 - i];
  }
  appendBytes(outputBuffer, out, static_cast<size_t>(len));
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);

  long long dimensionValue = 0;
  long long categoryValue = 0;
  if (nextInt64(inputData, scanPos, dimensionValue) &&
      dimensionValue > 0 &&
      nextInt64(inputData, scanPos, categoryValue)) {
    int dimension = static_cast<int>(dimensionValue);
    long long totalSum = 0;
    long long largestValue = -1000000000000LL;
    long long smallestValue = 1000000000000LL;
    for (int rowIndex = 0; rowIndex < dimension; rowIndex++) {
      for (int columnIndex = 0; columnIndex < dimension; columnIndex++) {
        if (columnIndex != 0) {
          appendChar(outputBuffer, ' ');
        }
        long long cellValue = static_cast<long long>(rowIndex) +
                              static_cast<long long>(columnIndex) - categoryValue;
        appendLong(outputBuffer, cellValue);
        totalSum += cellValue;
        if (cellValue > largestValue) {
          largestValue = cellValue;
        }
        if (cellValue < smallestValue) {
          smallestValue = cellValue;
        }
      }
      appendChar(outputBuffer, '\n');
    }
    appendLong(outputBuffer, totalSum);
    appendChar(outputBuffer, '\n');
    appendLong(outputBuffer, largestValue);
    appendChar(outputBuffer, '\n');
    appendLong(outputBuffer, smallestValue);
    appendChar(outputBuffer, '\n');
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
