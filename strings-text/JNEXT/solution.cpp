#include <algorithm>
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

int readDigit() {
  int c = readChar();
  while (c != -1 && (c < '0' || c > '9')) c = readChar();
  return c == -1 ? -1 : c - '0';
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
}

int main() {
  int caseCount = fastio::readInt();
  if (caseCount < 0) return 0;
  static char digits[1000000];
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int digitCount = fastio::readInt();
    for (int index = 0; index < digitCount; index++)
      digits[index] = static_cast<char>(fastio::readDigit());
    int pivot = digitCount - 2;
    while (pivot >= 0 && digits[pivot] >= digits[pivot + 1]) pivot--;
    if (pivot < 0) {
      fastio::writeText("-1\n");
      continue;
    }
    int swapIndex = digitCount - 1;
    while (digits[swapIndex] <= digits[pivot]) swapIndex--;
    std::swap(digits[pivot], digits[swapIndex]);
    std::reverse(digits + pivot + 1, digits + digitCount);
    for (int index = 0; index < digitCount; index++)
      fastio::writeChar(static_cast<char>('0' + digits[index]));
    fastio::writeChar('\n');
  }
  fastio::flush();
  return 0;
}
