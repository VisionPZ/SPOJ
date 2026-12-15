#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

const int kMaxSize = 100000;

char inputBuffer[1 << 16];
int inputPosition = 0;
int inputLength = 0;
int counts[kMaxSize + 1];

int readChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    inputPosition = 0;
    if (inputLength == 0) return -1;
  }
  return inputBuffer[inputPosition++];
}

int readInt() {
  int current = readChar();
  while (current != -1 && (current < '0' || current > '9')) current = readChar();
  if (current == -1) return -1;
  int value = 0;
  while (current >= '0' && current <= '9') {
    value = value * 10 + (current - '0');
    current = readChar();
  }
  return value;
}

}

int main() {
  int caseCount = readInt();
  if (caseCount < 1) return 0;
  std::vector<int> sizes;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int boxCount = readInt();
    if (boxCount < 1) return 0;
    std::fill(counts, counts + kMaxSize + 1, 0);
    for (int index = 0; index < boxCount; index++) {
      int value = readInt();
      if (value < 1 || value > kMaxSize) return 0;
      counts[value]++;
    }
    sizes.clear();
    sizes.reserve(boxCount);
    for (int value = 1; value <= kMaxSize; value++) {
      for (int copy = 0; copy < counts[value]; copy++) sizes.push_back(value);
    }
    int inner = 0;
    int hidden = 0;
    for (int outer = 0; outer < boxCount; outer++) {
      if (inner < outer && 2LL * sizes[inner] <= sizes[outer]) {
        inner++;
        hidden++;
      }
    }
    std::printf("Case %d: %d\n", caseIndex, boxCount - hidden);
  }
  return 0;
}
