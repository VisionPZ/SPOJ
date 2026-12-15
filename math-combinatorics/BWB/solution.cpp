#include <cstdio>

namespace {

constexpr int MOD = 1000000007;
constexpr int MAX_K = 100;
constexpr int MAX_N = 10000;
constexpr int BLOCK = 1 << 16;

int answerTable[MAX_K + 1][MAX_N];

class FastInput {
 public:
  int nextInt() {
    int value = 0;
    int digit = readChar();
    while (digit < '0' || digit > '9') {
      if (digit == EOF) return -1;
      digit = readChar();
    }
    while (digit >= '0' && digit <= '9') {
      value = value * 10 + (digit - '0');
      digit = readChar();
    }
    return value;
  }

 private:
  int readChar() {
    if (position == length) {
      length = static_cast<int>(std::fread(buffer, 1, BLOCK, stdin));
      position = 0;
      if (length == 0) return EOF;
    }
    return buffer[position++];
  }

  char buffer[BLOCK];
  int position = 0;
  int length = 0;
};

char outputBuffer[BLOCK];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void writeAnswer(int value) {
  char digits[12];
  int digitCount = 0;
  if (value == 0) digits[digitCount++] = '0';
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (digitCount > 0) {
    if (outputLength == BLOCK) flushOutput();
    outputBuffer[outputLength++] = digits[--digitCount];
  }
  if (outputLength == BLOCK) flushOutput();
  outputBuffer[outputLength++] = '\n';
}

}

int main() {
  int powersOfTwo[MAX_N + 1];
  powersOfTwo[0] = 1;
  for (int index = 1; index <= MAX_N; index++) {
    powersOfTwo[index] = static_cast<int>(2LL * powersOfTwo[index - 1] % MOD);
  }
  int prefixSums[MAX_N + 1];
  for (int blackLimit = 1; blackLimit <= MAX_K; blackLimit++) {
    answerTable[blackLimit][0] = 1;
    prefixSums[0] = 0;
    prefixSums[1] = 1;
    for (int length = 1; length < MAX_N; length++) {
      int value;
      if (length < blackLimit) {
        value = powersOfTwo[length];
      } else {
        value = prefixSums[length] - prefixSums[length - blackLimit];
        if (value < 0) value += MOD;
      }
      answerTable[blackLimit][length] = value;
      int nextPrefix = prefixSums[length] + value;
      if (nextPrefix >= MOD) nextPrefix -= MOD;
      prefixSums[length + 1] = nextPrefix;
    }
  }

  FastInput input;
  int caseCount = input.nextInt();
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int beadCount = input.nextInt();
    int blackLimit = input.nextInt();
    if (beadCount < 1 || blackLimit < 1) break;
    writeAnswer(answerTable[blackLimit][beadCount - 1]);
  }
  flushOutput();
  return 0;
}
