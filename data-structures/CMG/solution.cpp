#include <cstdio>

namespace {

constexpr int kBufferSize = 1 << 20;

char inputBuffer[kBufferSize];
int inputLength = 0;
int inputPosition = 0;

int readByte() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, kBufferSize, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

int readInt() {
  int byte = readByte();
  while (byte != -1 && (byte < '0' || byte > '9')) byte = readByte();
  int value = 0;
  while (byte >= '0' && byte <= '9') {
    value = value * 10 + (byte - '0');
    byte = readByte();
  }
  return value;
}

int readOperation() {
  int byte = readByte();
  while (byte != -1 && byte != 'A' && byte != 'R' && byte != 'Q') byte = readByte();
  return byte;
}

char outputBuffer[kBufferSize];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void writeByte(char value) {
  if (outputLength == kBufferSize) flushOutput();
  outputBuffer[outputLength++] = value;
}

void writeInt(int value) {
  char digits[12];
  int count = 0;
  if (value == 0) digits[count++] = '0';
  while (value > 0) {
    digits[count++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (count > 0) writeByte(digits[--count]);
}

void writeText(const char* text) {
  for (; *text != '\0'; ++text) writeByte(*text);
}

}

int main() {
  int caseCount = readInt();
  if (caseCount <= 0) return 0;
  static int maxima[100005];
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    writeText("Case ");
    writeInt(caseIndex);
    writeText(":\n");
    int operationCount = readInt();
    int depth = 0;
    for (int operation = 0; operation < operationCount; ++operation) {
      int kind = readOperation();
      if (kind == 'A') {
        int size = readInt();
        maxima[depth] = (depth == 0 || size > maxima[depth - 1]) ? size : maxima[depth - 1];
        ++depth;
      } else if (kind == 'R') {
        if (depth > 0) --depth;
      } else if (kind == 'Q') {
        if (depth == 0) {
          writeText("Empty\n");
        } else {
          writeInt(maxima[depth - 1]);
          writeByte('\n');
        }
      }
    }
  }
  flushOutput();
  return 0;
}
