#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {

constexpr int kBufferBytes = 1 << 16;

char inputBuffer[kBufferBytes];
int inputLength = 0;
int inputPosition = 0;

bool refillInput() {
  inputLength = static_cast<int>(std::fread(inputBuffer, 1, kBufferBytes, stdin));
  inputPosition = 0;
  return inputLength > 0;
}

char nextChar() {
  while (inputPosition == inputLength) {
    if (!refillInput()) return '\0';
  }
  return inputBuffer[inputPosition++];
}

bool readInteger(long long &value) {
  char current = nextChar();
  while (current == ' ' || current == '\n' || current == '\r' || current == '\t') {
    current = nextChar();
  }
  if (current < '0' || current > '9') return false;
  value = 0;
  while (current >= '0' && current <= '9') {
    value = value * 10 + (current - '0');
    current = nextChar();
  }
  return true;
}

bool readToken(std::string &token) {
  char current = nextChar();
  while (current == ' ' || current == '\n' || current == '\r' || current == '\t') {
    current = nextChar();
  }
  if (current == '\0') return false;
  token.clear();
  while (current != '\0' && current != ' ' && current != '\n' && current != '\r' &&
         current != '\t') {
    token.push_back(current);
    current = nextChar();
  }
  return true;
}

}

int main() {
  long long caseCount = 0;
  if (!readInteger(caseCount)) return 0;
  std::string comparisons;
  std::string pattern;
  std::vector<int> failureTable;
  std::string output;
  for (long long test = 0; test < caseCount; test++) {
    long long hillCount = 0;
    if (!readInteger(hillCount)) return 0;
    comparisons.clear();
    long long previousHeight = 0;
    if (!readInteger(previousHeight)) return 0;
    for (long long index = 1; index < hillCount; index++) {
      long long currentHeight = 0;
      if (!readInteger(currentHeight)) return 0;
      if (currentHeight > previousHeight) {
        comparisons.push_back('G');
      } else if (currentHeight < previousHeight) {
        comparisons.push_back('L');
      } else {
        comparisons.push_back('E');
      }
      previousHeight = currentHeight;
    }
    if (!readToken(pattern)) return 0;
    failureTable.assign(pattern.size(), 0);
    for (std::size_t index = 1; index < pattern.size(); index++) {
      std::size_t fallback = static_cast<std::size_t>(failureTable[index - 1]);
      while (fallback > 0 && pattern[index] != pattern[fallback]) {
        fallback = static_cast<std::size_t>(failureTable[fallback - 1]);
      }
      if (pattern[index] == pattern[fallback]) fallback++;
      failureTable[index] = static_cast<int>(fallback);
    }
    bool found = false;
    std::size_t matched = 0;
    for (char comparison : comparisons) {
      while (matched > 0 && comparison != pattern[matched]) {
        matched = static_cast<std::size_t>(failureTable[matched - 1]);
      }
      if (comparison == pattern[matched]) matched++;
      if (matched == pattern.size()) {
        found = true;
        break;
      }
    }
    output += found ? "YES\n" : "NO\n";
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
