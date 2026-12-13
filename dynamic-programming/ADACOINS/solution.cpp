#include <bitset>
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

bool readInt(int &value) {
  int character = readChar();
  while (character != -1 && (character < '0' || character > '9')) {
    character = readChar();
  }
  if (character == -1) return false;
  value = 0;
  while (character >= '0' && character <= '9') {
    value = value * 10 + (character - '0');
    character = readChar();
  }
  return true;
}

char outputBuffer[bufferSize];
int outputLength = 0;

void flush() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void writeChar(char character) {
  if (outputLength == bufferSize) flush();
  outputBuffer[outputLength++] = character;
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

constexpr int maximumSum = 100000;

int main() {
  int coinCount = 0;
  int queryCount = 0;
  if (!fastio::readInt(coinCount)) return 0;
  if (!fastio::readInt(queryCount)) return 0;
  std::bitset<maximumSum + 1> reachable;
  reachable[0] = true;
  for (int index = 0; index < coinCount; index++) {
    int value = 0;
    if (!fastio::readInt(value)) return 0;
    reachable |= reachable << value;
  }
  static int prefix[maximumSum + 1];
  for (int value = 1; value <= maximumSum; value++) {
    prefix[value] = prefix[value - 1] + (reachable[value] ? 1 : 0);
  }
  for (int query = 0; query < queryCount; query++) {
    int begin = 0;
    int end = 0;
    if (!fastio::readInt(begin)) return 0;
    if (!fastio::readInt(end)) return 0;
    fastio::writeInt(prefix[end] - prefix[begin - 1]);
    fastio::writeChar('\n');
  }
  fastio::flush();
  return 0;
}
