#include <cstdint>
#include <cstdio>
#include <string>

typedef unsigned long long u64;
typedef unsigned __int128 u128;

static std::string inputData;
static std::string outputBuffer;
static size_t scanPosition = 0;

static u64 nextInteger() {
  while (scanPosition < inputData.size() &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
    ++scanPosition;
  }
  u64 value = 0;
  while (scanPosition < inputData.size() &&
         inputData[scanPosition] >= '0' && inputData[scanPosition] <= '9') {
    value = value * 10 + (u64)(inputData[scanPosition] - '0');
    ++scanPosition;
  }
  return value;
}

static u128 pairsOf(u64 value) {
  return (u128)value * (value - 1) / 2;
}

static u128 triplesOf(u64 value) {
  return (u128)value * (value - 1) * (value - 2) / 6;
}

static void appendUnsigned(u128 value) {
  char digits[40];
  int length = 0;
  if (value == 0) {
    outputBuffer.push_back('0');
  } else {
    while (value > 0) {
      digits[length++] = (char)('0' + (int)(value % 10));
      value /= 10;
    }
    while (length > 0) {
      outputBuffer.push_back(digits[--length]);
    }
  }
  outputBuffer.push_back('\n');
  if (outputBuffer.size() >= (size_t)(1 << 17)) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

int main() {
  char chunk[1 << 20];
  size_t received;
  while ((received = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, received);
  }
  u64 testCount = nextInteger();
  for (u64 caseIndex = 0; caseIndex < testCount; ++caseIndex) {
    u64 teamCount = nextInteger();
    if (teamCount < 3) {
      appendUnsigned(0);
      continue;
    }
    u128 degreeSum = (u128)teamCount * (teamCount - 1) / 2;
    u64 baseDegree = (u64)(degreeSum / teamCount);
    u64 extraCount = (u64)(degreeSum % teamCount);
    u128 transitiveCount = (u128)extraCount * pairsOf(baseDegree + 1) +
                           (u128)(teamCount - extraCount) * pairsOf(baseDegree);
    appendUnsigned(triplesOf(teamCount) - transitiveCount);
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
