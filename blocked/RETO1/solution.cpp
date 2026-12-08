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

static bool nextInt64(const std::string &data, size_t &pos, int64_t &value) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9') && data[pos] != '-') {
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
  int64_t parsed = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    parsed = parsed * 10 + static_cast<int64_t>(data[pos] - '0');
    pos++;
  }
  value = negative ? -parsed : parsed;
  return true;
}

struct TypedCase {
  size_t firstTime;
  int64_t wordCount;
  int64_t delay;
};

static bool caseIsLegal(const std::vector<int64_t> &values, size_t start,
                        int64_t wordCount, int64_t delay) {
  if (wordCount < 1 || wordCount > 100000) {
    return false;
  }
  if (delay < 1 || delay > 1000000000) {
    return false;
  }
  if (start + static_cast<size_t>(wordCount) > values.size()) {
    return false;
  }
  for (int64_t offset = 0; offset < wordCount; offset++) {
    int64_t moment = values[start + offset];
    if (moment < 1 || moment > 1000000000) {
      return false;
    }
    if (offset > 0 && moment <= values[start + offset - 1]) {
      return false;
    }
  }
  return true;
}

static bool onlyTrailingZeros(const std::vector<int64_t> &values, size_t pos) {
  for (; pos < values.size(); pos++) {
    if (values[pos] != 0) {
      return false;
    }
  }
  return true;
}

static bool parsePlain(const std::vector<int64_t> &values, std::vector<TypedCase> &cases) {
  cases.clear();
  size_t pos = 0;
  while (pos < values.size() && values[pos] != 0) {
    if (pos + 1 >= values.size()) {
      return false;
    }
    int64_t wordCount = values[pos];
    int64_t delay = values[pos + 1];
    if (!caseIsLegal(values, pos + 2, wordCount, delay)) {
      return false;
    }
    cases.push_back(TypedCase{pos + 2, wordCount, delay});
    pos += 2 + static_cast<size_t>(wordCount);
  }
  return onlyTrailingZeros(values, pos);
}

static bool parseLeadingCount(const std::vector<int64_t> &values, std::vector<TypedCase> &cases) {
  cases.clear();
  if (values.empty()) {
    return false;
  }
  int64_t declaredCases = values[0];
  if (declaredCases < 1 || declaredCases > 100000) {
    return false;
  }
  size_t pos = 1;
  for (int64_t index = 0; index < declaredCases; index++) {
    if (pos + 1 >= values.size()) {
      return false;
    }
    int64_t wordCount = values[pos];
    int64_t delay = values[pos + 1];
    if (!caseIsLegal(values, pos + 2, wordCount, delay)) {
      return false;
    }
    cases.push_back(TypedCase{pos + 2, wordCount, delay});
    pos += 2 + static_cast<size_t>(wordCount);
  }
  return onlyTrailingZeros(values, pos);
}

static int64_t remainingWords(const std::vector<int64_t> &values, const TypedCase &current) {
  int64_t remaining = 1;
  int64_t previousTime = values[current.firstTime];
  for (int64_t offset = 1; offset < current.wordCount; offset++) {
    int64_t moment = values[current.firstTime + offset];
    if (moment - previousTime > current.delay) {
      remaining = 1;
    } else {
      remaining++;
    }
    previousTime = moment;
  }
  return remaining;
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  std::vector<int64_t> values;
  int64_t parsedValue = 0;
  while (nextInt64(inputData, scanPos, parsedValue)) {
    values.push_back(parsedValue);
  }

  std::vector<TypedCase> plainCases;
  std::vector<TypedCase> countedCases;
  bool plainValid = parsePlain(values, plainCases);
  bool countedValid = parseLeadingCount(values, countedCases);

  std::vector<TypedCase> chosen;
  if (countedValid && !plainValid) {
    chosen = countedCases;
  } else if (plainValid) {
    chosen = plainCases;
  } else if (countedValid) {
    chosen = countedCases;
  } else {
    chosen = plainCases;
    if (chosen.empty() && values.size() >= 2) {
      chosen.push_back(TypedCase{2, values[0], values[1]});
    }
  }

  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);
  for (const TypedCase &current : chosen) {
    outputBuffer.append(std::to_string(remainingWords(values, current)));
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= static_cast<size_t>(flushBlockBytes)) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
