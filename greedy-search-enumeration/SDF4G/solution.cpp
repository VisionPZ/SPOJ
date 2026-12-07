#include <cstdio>
#include <string>
#include <vector>

static const size_t flushBlockBytes = 1 << 17;

static std::string readInputBytes() {
  std::string data;
  char chunk[4096];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static bool readLimitText(const std::string &data, std::string &limitText, bool &isNegative) {
  size_t pos = 0;
  while (pos < data.size() && data[pos] != '-' && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  isNegative = data[pos] == '-';
  if (isNegative) {
    pos++;
  }
  size_t start = pos;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    pos++;
  }
  size_t firstSignificant = start;
  while (firstSignificant < pos && data[firstSignificant] == '0') {
    firstSignificant++;
  }
  if (firstSignificant == pos) {
    limitText = "0";
  } else {
    limitText.assign(data, firstSignificant, pos - firstSignificant);
  }
  return true;
}

static bool withinLimit(const std::string &candidate, const std::string &limitText) {
  if (candidate.size() != limitText.size()) {
    return candidate.size() < limitText.size();
  }
  return candidate <= limitText;
}

static void flushIfFull(std::string &outputBuffer) {
  if (outputBuffer.size() >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void emitNumber(std::string &outputBuffer, const std::string &numberText) {
  outputBuffer.append(numberText);
  outputBuffer.push_back(' ');
  flushIfFull(outputBuffer);
}

int main() {
  std::string inputBytes = readInputBytes();
  std::string limitText;
  bool isNegative = false;
  if (!readLimitText(inputBytes, limitText, isNegative)) {
    return 0;
  }

  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes + 64);
  if (!isNegative) {
    emitNumber(outputBuffer, "0");
    std::vector<std::string> levelPrefixes;
    std::vector<std::string> childPrefixes;
    for (char firstDigit = '1'; firstDigit <= '9'; firstDigit++) {
      std::string candidate(1, firstDigit);
      if (withinLimit(candidate, limitText)) {
        levelPrefixes.push_back(candidate);
      }
    }
    while (!levelPrefixes.empty()) {
      childPrefixes.clear();
      for (size_t index = 0; index < levelPrefixes.size(); index++) {
        const std::string &prefix = levelPrefixes[index];
        emitNumber(outputBuffer, prefix);
        char lastDigit = prefix.back();
        if (lastDigit > '0') {
          std::string candidate = prefix;
          candidate.push_back(static_cast<char>(lastDigit - 1));
          if (withinLimit(candidate, limitText)) {
            childPrefixes.push_back(candidate);
          }
        }
        if (lastDigit < '9') {
          std::string candidate = prefix;
          candidate.push_back(static_cast<char>(lastDigit + 1));
          if (withinLimit(candidate, limitText)) {
            childPrefixes.push_back(candidate);
          }
        }
      }
      levelPrefixes.swap(childPrefixes);
    }
  }

  outputBuffer.append("\nAilafyuU\n");
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
