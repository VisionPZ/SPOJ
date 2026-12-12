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

int main() {
  int friendCount = fastio::readInt();
  if (friendCount < 0) friendCount = 0;
  int quarterCount = 0;
  int halfCount = 0;
  int threeQuarterCount = 0;
  for (int index = 0; index < friendCount; index++) {
    int numerator = fastio::readInt();
    int denominator = fastio::readInt();
    int quarters = numerator * 4 / denominator;
    if (quarters == 1) quarterCount++;
    else if (quarters == 2) halfCount++;
    else threeQuarterCount++;
  }
  int pizzas = threeQuarterCount;
  int paired = quarterCount < threeQuarterCount ? quarterCount : threeQuarterCount;
  quarterCount -= paired;
  int freeQuarters = threeQuarterCount - paired;
  pizzas += halfCount / 2;
  if (halfCount % 2 != 0) {
    pizzas++;
    freeQuarters += 2;
  }
  quarterCount -= freeQuarters;
  if (quarterCount < 0) quarterCount = 0;
  pizzas += (quarterCount + 3) / 4;
  pizzas++;
  fastio::writeInt(pizzas);
  fastio::writeChar('\n');
  fastio::flush();
  return 0;
}
