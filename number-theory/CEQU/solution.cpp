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

void writeText(const char* text) {
  while (*text != '\0') writeChar(*text++);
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

int gcd(int first, int second) {
  while (second != 0) {
    int remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}

int main() {
  int caseCount = fastio::readInt();
  if (caseCount < 0) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int first = fastio::readInt();
    int second = fastio::readInt();
    int target = fastio::readInt();
    fastio::writeText("Case ");
    fastio::writeInt(caseIndex);
    fastio::writeText(target % gcd(first, second) == 0 ? ": Yes\n" : ": No\n");
  }
  fastio::flush();
  return 0;
}
