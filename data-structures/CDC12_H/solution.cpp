#include <cstdio>
#include <cstring>

namespace {

constexpr int MAX_N = 100000;

int treeA[MAX_N + 2];
long long treeB[MAX_N + 2];

char inputBuffer[1 << 22];
size_t inputPosition = 0;
size_t inputLength = 0;

inline int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
    inputPosition = 0;
    if (inputLength == 0) return -1;
  }
  return inputBuffer[inputPosition++];
}

inline int readInt() {
  int c = nextChar();
  while (c != -1 && (c < '0' || c > '9') && c != '-') c = nextChar();
  int sign = 1;
  if (c == '-') {
    sign = -1;
    c = nextChar();
  }
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = nextChar();
  }
  return value * sign;
}

inline int readKind() {
  int c = nextChar();
  while (c != -1 && !(c >= 'a' && c <= 'z') && !(c >= 'A' && c <= 'Z')) c = nextChar();
  return c;
}

char outputBuffer[1 << 20];
size_t outputLength = 0;

inline void flushOutput() {
  if (outputLength) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

inline void putChar(char c) {
  if (outputLength == sizeof(outputBuffer)) flushOutput();
  outputBuffer[outputLength++] = c;
}

void putText(const char* text) {
  while (*text) putChar(*text++);
}

void putInt(long long value) {
  if (value < 0) {
    putChar('-');
    value = -value;
  }
  char digits[24];
  int count = 0;
  do {
    digits[count++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value);
  while (count) putChar(digits[--count]);
}

inline void update(int n, int position, int delta, long long weighted) {
  for (int index = position; index <= n; index += index & -index) {
    treeA[index] += delta;
    treeB[index] += weighted;
  }
}

inline long long prefixSum(int position) {
  long long sumA = 0;
  long long sumB = 0;
  for (int index = position; index > 0; index -= index & -index) {
    sumA += treeA[index];
    sumB += treeB[index];
  }
  return sumA * position - sumB;
}

}

int main() {
  int testCount = readInt();
  for (int test = 1; test <= testCount; test++) {
    int n = readInt();
    int queryCount = readInt();
    std::memset(treeA, 0, sizeof(int) * static_cast<size_t>(n + 1));
    std::memset(treeB, 0, sizeof(long long) * static_cast<size_t>(n + 1));
    putText("Scenario #");
    putInt(test);
    putText(":\n");
    for (int query = 0; query < queryCount; query++) {
      int kind = readKind();
      int left = readInt();
      int right = readInt();
      if (left > right) {
        int temporary = left;
        left = right;
        right = temporary;
      }
      if (kind == 'm' || kind == 'M') {
        update(n, left, 1, left - 1);
        if (right < n) update(n, right + 1, -1, -right);
        putText("OK\n");
      } else {
        putInt(prefixSum(right) - prefixSum(left - 1));
        putChar('\n');
      }
    }
  }
  flushOutput();
  return 0;
}
