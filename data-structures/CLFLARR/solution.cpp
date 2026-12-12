#include <cstdio>

namespace fastio {
constexpr int bufferSize = 1 << 20;
char inputBuffer[bufferSize];
int inputPosition = 0;
int inputLength = 0;

int readChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, bufferSize, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

int readInt() {
  int c = readChar();
  while (c != -1 && (c < '0' || c > '9')) c = readChar();
  if (c == -1) return -1;
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = readChar();
  }
  return value;
}

char outputBuffer[bufferSize];
int outputLength = 0;

void flush() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void writeChar(char c) {
  if (outputLength == bufferSize) flush();
  outputBuffer[outputLength++] = c;
}

void writeInt(int value) {
  char digits[12];
  int length = 0;
  if (value == 0) digits[length++] = '0';
  while (value > 0) {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (length > 0) writeChar(digits[--length]);
}
}

constexpr int maximumSize = 200000;
int nextUnpainted[maximumSize + 2];
int finalColor[maximumSize + 2];
int queryLeft[maximumSize];
int queryRight[maximumSize];
int queryColor[maximumSize];

int find(int node) {
  int root = node;
  while (nextUnpainted[root] != root) root = nextUnpainted[root];
  while (nextUnpainted[node] != root) {
    int following = nextUnpainted[node];
    nextUnpainted[node] = root;
    node = following;
  }
  return root;
}

int main() {
  int size = fastio::readInt();
  int queryCount = fastio::readInt();
  if (size < 0 || queryCount < 0) return 0;
  for (int index = 1; index <= size + 1; index++) nextUnpainted[index] = index;
  for (int index = 0; index < queryCount; index++) {
    queryLeft[index] = fastio::readInt();
    queryRight[index] = fastio::readInt();
    queryColor[index] = fastio::readInt();
    if (queryLeft[index] < 1) queryLeft[index] = 1;
    if (queryRight[index] > size) queryRight[index] = size;
  }
  for (int index = queryCount - 1; index >= 0; index--) {
    int position = find(queryLeft[index]);
    while (position <= queryRight[index]) {
      finalColor[position] = queryColor[index];
      nextUnpainted[position] = find(position + 1);
      position = find(position);
    }
  }
  for (int index = 1; index <= size; index++) {
    fastio::writeInt(finalColor[index]);
    fastio::writeChar('\n');
  }
  fastio::flush();
  return 0;
}
