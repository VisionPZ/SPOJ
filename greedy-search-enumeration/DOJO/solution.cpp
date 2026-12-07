#include <cstdio>
#include <cstring>

namespace {

constexpr int readBlockBytes = 1 << 16;
constexpr int writeBlockBytes = 1 << 17;
constexpr int possibleLineBytes = 10;
constexpr int impossibleLineBytes = 12;

char readBlock[readBlockBytes];
int readLength = 0;
int readPos = 0;

inline int takeChar() {
  if (readPos == readLength) {
    readLength = static_cast<int>(fread(readBlock, 1, readBlockBytes, stdin));
    readPos = 0;
    if (readLength <= 0) return -1;
  }
  return static_cast<unsigned char>(readBlock[readPos++]);
}

inline void skipSeparators(int &ch) {
  while (ch != -1 && (ch < '0' || ch > '9')) ch = takeChar();
}

long long readInteger() {
  int ch = takeChar();
  skipSeparators(ch);
  long long value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = takeChar();
  }
  return value;
}

int readParity() {
  int ch = takeChar();
  skipSeparators(ch);
  int lastDigit = 0;
  while (ch >= '0' && ch <= '9') {
    lastDigit = ch - '0';
    ch = takeChar();
  }
  return lastDigit & 1;
}

char writeBlock[writeBlockBytes];
int writeLength = 0;

void flushOutput() {
  if (writeLength > 0) {
    fwrite(writeBlock, 1, static_cast<size_t>(writeLength), stdout);
    writeLength = 0;
  }
}

inline void appendText(const char *text, int length) {
  if (writeLength + length > writeBlockBytes) flushOutput();
  memcpy(writeBlock + writeLength, text, static_cast<size_t>(length));
  writeLength += length;
}

}

int main() {
  const long long caseCount = readInteger();
  static const char possibleLine[] = "Possible.\n";
  static const char impossibleLine[] = "Impossible.\n";
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    const int rowParity = readParity();
    const int columnParity = readParity();
    const int pitRowParity = readParity();
    const int pitColumnParity = readParity();
    if (rowParity == 1 && columnParity == 1 && pitRowParity == pitColumnParity) {
      appendText(possibleLine, possibleLineBytes);
    } else {
      appendText(impossibleLine, impossibleLineBytes);
    }
  }
  flushOutput();
  return 0;
}
