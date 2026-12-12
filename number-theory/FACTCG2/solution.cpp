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

constexpr int maximumValue = 10000000;
int smallestPrimeFactor[maximumValue + 1];

int main() {
  for (int value = 2; value <= maximumValue; value++) {
    if (smallestPrimeFactor[value] != 0) continue;
    for (int multiple = value; multiple <= maximumValue; multiple += value) {
      if (smallestPrimeFactor[multiple] == 0) smallestPrimeFactor[multiple] = value;
    }
  }
  int value;
  while ((value = fastio::readInt()) != -1) {
    fastio::writeChar('1');
    for (int remaining = value; remaining > 1; remaining /= smallestPrimeFactor[remaining]) {
      fastio::writeText(" x ");
      fastio::writeInt(smallestPrimeFactor[remaining]);
    }
    fastio::writeChar('\n');
  }
  fastio::flush();
  return 0;
}
