#include <algorithm>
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

static int64_t nextInt64(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  int64_t value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + static_cast<int64_t>(data[pos] - '0');
    pos++;
  }
  return value;
}

struct FractionView {
  std::vector<std::string> lines;
  int blockWidth;
};

static FractionView buildFraction(const std::vector<int64_t> &terms, int startIndex) {
  FractionView result;
  int termCount = static_cast<int>(terms.size());
  if (startIndex >= termCount - 1) {
    result.lines.push_back("1");
    result.blockWidth = 1;
    return result;
  }
  FractionView sub = buildFraction(terms, startIndex + 1);
  int64_t currentTerm = terms[startIndex];
  std::string termStr = std::to_string(currentTerm);
  std::string termBar(static_cast<size_t>(sub.blockWidth), '-');
  std::string termLine = termStr + ".+." + termBar;
  int newWidth = static_cast<int>(termLine.size());
  int maxWidth = std::max(newWidth, sub.blockWidth);
  for (auto &line : sub.lines) {
    int padNeeded = maxWidth - static_cast<int>(line.size());
    if (padNeeded > 0) {
      line = std::string(static_cast<size_t>(padNeeded), '.') + line;
    }
  }
  int termPad = maxWidth - static_cast<int>(termLine.size());
  if (termPad > 0) {
    termLine = std::string(static_cast<size_t>(termPad), '.') + termLine;
  }
  std::string numeratorLine(static_cast<size_t>(maxWidth), '.');
  int numPos = maxWidth - sub.blockWidth / 2 - 1;
  if (numPos >= 0 && numPos < maxWidth) {
    numeratorLine[numPos] = '1';
  }
  std::vector<std::string> newLines;
  newLines.push_back(numeratorLine);
  newLines.push_back(termLine);
  newLines.insert(newLines.end(), sub.lines.begin(), sub.lines.end());
  result.lines = std::move(newLines);
  result.blockWidth = maxWidth;
  return result;
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  std::string outputBuffer;
  int caseNumber = 0;
  while (true) {
    int64_t p = nextInt64(inputData, scanPos);
    int64_t q = nextInt64(inputData, scanPos);
    if (p == 0 && q == 0) break;
    caseNumber++;
    std::vector<int64_t> terms;
    int64_t num = p, den = q;
    while (den != 0) {
      int64_t a = num / den;
      terms.push_back(a);
      int64_t rem = num % den;
      num = den;
      den = rem;
    }
    int lastIdx = static_cast<int>(terms.size()) - 1;
    if (terms[lastIdx] != 1) {
      terms[lastIdx]--;
      terms.push_back(1);
    }
    FractionView rendered = buildFraction(terms, 0);
    outputBuffer += "Case " + std::to_string(caseNumber) + ":\n";
    outputBuffer += std::to_string(p) + " / " + std::to_string(q) + "\n";
    for (const auto &line : rendered.lines) {
      outputBuffer += line + "\n";
    }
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