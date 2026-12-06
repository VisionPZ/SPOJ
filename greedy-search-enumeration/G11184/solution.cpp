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

static bool nextInteger(const std::string &data, size_t &pos, size_t stop,
                        long long &value) {
  while (pos < stop) {
    char current = data[pos];
    if (current == '-') {
      if (pos + 1 < stop && data[pos + 1] >= '0' && data[pos + 1] <= '9') {
        break;
      }
      pos++;
      continue;
    }
    if (current >= '0' && current <= '9') {
      break;
    }
    pos++;
  }
  if (pos >= stop) {
    return false;
  }
  bool negative = false;
  if (data[pos] == '-') {
    negative = true;
    pos++;
  }
  unsigned long long magnitude = 0;
  while (pos < stop && data[pos] >= '0' && data[pos] <= '9') {
    magnitude = magnitude * 10ULL + static_cast<unsigned long long>(data[pos] - '0');
    pos++;
  }
  value = negative ? static_cast<long long>(0ULL - magnitude)
                   : static_cast<long long>(magnitude);
  return true;
}

static void appendLiteral(std::string &outBuffer, const char *text) {
  outBuffer.append(text);
  if (static_cast<int>(outBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outBuffer.data(), 1, outBuffer.size(), stdout);
    outBuffer.clear();
  }
}

static bool isJollySequence(const std::vector<long long> &values,
                            std::vector<unsigned char> &seenDifferences) {
  size_t valueCount = values.size();
  if (valueCount == 0) {
    return false;
  }
  if (seenDifferences.size() < valueCount) {
    seenDifferences.assign(valueCount, 0);
  } else {
    for (size_t idx = 0; idx < valueCount; idx++) {
      seenDifferences[idx] = 0;
    }
  }
  int distinctCount = 0;
  for (size_t idx = 0; idx + 1 < valueCount; idx++) {
    long long cur = values[idx + 1];
    long long prev = values[idx];
    unsigned long long diff = cur >= prev
        ? static_cast<unsigned long long>(cur) - static_cast<unsigned long long>(prev)
        : static_cast<unsigned long long>(prev) - static_cast<unsigned long long>(cur);
    if (diff == 0 || diff >= static_cast<unsigned long long>(valueCount) ||
        seenDifferences[static_cast<size_t>(diff)] != 0) {
      return false;
    }
    seenDifferences[static_cast<size_t>(diff)] = 1;
    distinctCount++;
  }
  return distinctCount == static_cast<int>(valueCount) - 1;
}

int main() {
  std::string inputData = readInputBytes();
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes + 64);
  std::vector<long long> sequenceValues;
  std::vector<unsigned char> seenDifferences;

  size_t lineBegin = 0;
  bool reachedEnd = false;
  while (lineBegin < inputData.size() && !reachedEnd) {
    size_t lineEnd = inputData.find('\n', lineBegin);
    if (lineEnd == std::string::npos) {
      lineEnd = inputData.size();
    }
    size_t scanPos = lineBegin;
    long long headerValue = 0;
    if (nextInteger(inputData, scanPos, lineEnd, headerValue)) {
      if (headerValue == 0) {
        reachedEnd = true;
      } else {
        sequenceValues.clear();
        long long currentValue = 0;
        while (nextInteger(inputData, scanPos, lineEnd, currentValue)) {
          sequenceValues.push_back(currentValue);
        }
        appendLiteral(outputBuffer, isJollySequence(sequenceValues, seenDifferences)
                                       ? "Jolly\n"
                                       : "Not jolly\n");
      }
    }
    if (lineEnd == inputData.size()) {
      break;
    }
    lineBegin = lineEnd + 1;
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
