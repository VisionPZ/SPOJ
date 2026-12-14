#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
char inputBuffer[1 << 16];
std::size_t inputPosition = 0;
std::size_t inputLength = 0;

int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = std::fread(inputBuffer, 1, sizeof inputBuffer, stdin);
    inputPosition = 0;
    if (inputLength == 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

bool nextInt(long long &value) {
  int character = nextChar();
  while (character == ' ' || character == '\n' || character == '\r' || character == '\t') {
    character = nextChar();
  }
  if (character < 0) return false;
  long long result = 0;
  while (character >= '0' && character <= '9') {
    result = result * 10 + (character - '0');
    character = nextChar();
  }
  value = result;
  return true;
}
}

int main() {
  long long caseCount = 0;
  if (!nextInt(caseCount)) return 0;
  for (long long caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    long long machineCount = 0;
    long long target = 0;
    if (!nextInt(machineCount) || !nextInt(target)) return 0;
    std::vector<long long> qualities(static_cast<std::size_t>(machineCount));
    for (std::size_t index = 0; index < qualities.size(); index++) {
      if (!nextInt(qualities[index])) return 0;
    }
    std::sort(qualities.begin(), qualities.end());
    std::vector<long long> values;
    std::vector<long long> counts;
    for (std::size_t index = 0; index < qualities.size(); index++) {
      if (!values.empty() && values.back() == qualities[index]) {
        counts.back() += 1;
      } else {
        values.push_back(qualities[index]);
        counts.push_back(1);
      }
    }
    long long low = 1;
    long long high = values.front() * target;
    while (low < high) {
      long long middle = low + (high - low) / 2;
      long long produced = 0;
      for (std::size_t index = 0; index < values.size(); index++) {
        if (values[index] > middle) break;
        long long term = middle / values[index];
        if (term > target / counts[index]) {
          produced = target;
          break;
        }
        produced += term * counts[index];
        if (produced >= target) break;
      }
      if (produced >= target) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%lld\n", low);
  }
  return 0;
}