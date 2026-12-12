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

int main() {
  char token[4096];
  int gameNumber = 1;
  while (true) {
    int c = fastio::readChar();
    while (c != -1 && c != '0' && c != '1') c = fastio::readChar();
    if (c == -1) break;
    int length = 0;
    while ((c == '0' || c == '1') && length < 4095) {
      token[length++] = static_cast<char>(c);
      c = fastio::readChar();
    }
    int operations = 0;
    int parity = 0;
    for (int index = 0; index < length; index++) {
      if (((token[index] - '0') ^ parity) == 1) {
        operations++;
        parity ^= 1;
      }
    }
    fastio::writeText("Game #");
    fastio::writeInt(gameNumber++);
    fastio::writeText(": ");
    fastio::writeInt(operations);
    fastio::writeChar('\n');
  }
  fastio::flush();
  return 0;
}
