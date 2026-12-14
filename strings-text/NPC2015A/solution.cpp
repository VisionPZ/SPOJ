#include <cstdio>
#include <cstring>

namespace {

constexpr int kInputBuffer = 1 << 16;
constexpr int kOutputBuffer = 1 << 16;
constexpr int kMaxText = 1000000;

char inputBuffer[kInputBuffer];
int inputPosition = 0;
int inputLength = 0;

int readByte() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, kInputBuffer, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

bool isSpace(int value) {
  return value == ' ' || value == '\n' || value == '\r' || value == '\t';
}

int skipSpace() {
  int value = readByte();
  while (isSpace(value)) value = readByte();
  return value;
}

void readWord(char* target, int capacity, int& length) {
  length = 0;
  int value = skipSpace();
  while (value > 0 && !isSpace(value)) {
    if (length + 1 < capacity) target[length++] = static_cast<char>(value);
    value = readByte();
  }
}

bool readInt(int& result) {
  int value = skipSpace();
  if (value < 0) return false;
  result = 0;
  while (value >= '0' && value <= '9') {
    result = result * 10 + (value - '0');
    value = readByte();
  }
  return true;
}

char outputBuffer[kOutputBuffer];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void emit(const char* text, int length) {
  if (outputLength + length > kOutputBuffer) flushOutput();
  std::memcpy(outputBuffer + outputLength, text, length);
  outputLength += length;
}

}

int main() {
  static char text[kMaxText + 1];
  static int first[256];
  static int last[256];
  for (int index = 0; index < 256; index++) {
    first[index] = -1;
    last[index] = -1;
  }
  int textLength = 0;
  readWord(text, kMaxText + 1, textLength);
  for (int index = 0; index < textLength; index++) {
    int letter = static_cast<unsigned char>(text[index]);
    if (first[letter] < 0) first[letter] = index;
    last[letter] = index;
  }
  int queries = 0;
  if (!readInt(queries)) return 0;
  for (int query = 0; query < queries; query++) {
    char begin[8];
    char end[8];
    int beginLength = 0;
    int endLength = 0;
    readWord(begin, 8, beginLength);
    readWord(end, 8, endLength);
    if (beginLength == 0 || endLength == 0) break;
    int start = static_cast<unsigned char>(begin[0]);
    int finish = static_cast<unsigned char>(end[0]);
    bool found = first[start] >= 0 && last[finish] >= 0 && first[start] < last[finish];
    if (found) {
      emit("YA\n", 3);
    } else {
      emit("TIDAK\n", 6);
    }
  }
  flushOutput();
  return 0;
}
