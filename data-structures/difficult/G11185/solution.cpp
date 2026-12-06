#include <algorithm>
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

static int nextInt(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  int value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + (data[pos] - '0');
    pos++;
  }
  return value;
}

static bool descCmp(long long left, long long right) {
  return left > right;
}

static void appendBytes(std::string &outputBuffer, const char *text, size_t len) {
  outputBuffer.append(text, len);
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
  out[len] = '\n';
  appendBytes(outputBuffer, out, static_cast<size_t>(len + 1));
}

static void writeVector(std::string &outputBuffer, const std::vector<long long> &values) {
  for (size_t i = 0; i < values.size(); i++) {
    appendLong(outputBuffer, values[i]);
  }
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  int vectorSize = nextInt(inputData, scanPos);

  std::vector<long long> originalVector(vectorSize);
  std::vector<long long> evenValues;
  std::vector<long long> oddValues;
  evenValues.reserve(vectorSize / 2 + 1);
  oddValues.reserve(vectorSize / 2 + 1);

  for (int index = 0; index < vectorSize; index++) {
    long long position = static_cast<long long>(index + 1);
    long long cell = (position & 1LL) == 0 ? (position * position + 1LL)
                                           : (3LL * (position + 1LL));
    originalVector[index] = cell;
    if ((cell & 1LL) == 0) {
      evenValues.push_back(cell);
    } else {
      oddValues.push_back(cell);
    }
  }

  std::sort(evenValues.begin(), evenValues.end(), descCmp);
  std::sort(oddValues.begin(), oddValues.end());

  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);
  appendBytes(outputBuffer, "SIN ORDENAR\n", 12);
  writeVector(outputBuffer, originalVector);
  appendBytes(outputBuffer, "ORDENADO\n", 9);
  writeVector(outputBuffer, evenValues);
  writeVector(outputBuffer, oddValues);

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
