#include <cstdio>
#include <cstring>
#include <vector>

const int maxSide = 1025;
const int readBlockBytes = 1 << 16;
const int flushBlockBytes = 1 << 17;
const int maxNumberBytes = 24;

int tableSize;
long long fenwickTree[maxSide][maxSide];
long long currentMatrix[maxSide][maxSide];
char outputBuffer[flushBlockBytes];
int outputPos;

long long nextInt(const char* inputData, int& scanPos) {
  long long value = 0;
  int sign = 1;
  while (inputData[scanPos] <= ' ' && inputData[scanPos] != '\0')
    scanPos = scanPos + 1;
  if (inputData[scanPos] == '-') {
    sign = -1;
    scanPos = scanPos + 1;
  }
  while (inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + inputData[scanPos] - 48;
    scanPos = scanPos + 1;
  }
  return value * sign;
}

void flushOutput() {
  if (outputPos > 0) {
    fwrite(outputBuffer, 1, outputPos, stdout);
    outputPos = 0;
  }
}

void appendNewline() {
  if (outputPos >= flushBlockBytes)
    flushOutput();
  outputBuffer[outputPos] = '\n';
  outputPos = outputPos + 1;
}

void appendNumber(long long value) {
  if (outputPos + maxNumberBytes > flushBlockBytes)
    flushOutput();
  if (value < 0) {
    outputBuffer[outputPos] = '-';
    outputPos = outputPos + 1;
    value = -value;
  }
  char digits[20];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount] = '0';
    digitCount = digitCount + 1;
  } else {
    while (value > 0) {
      digits[digitCount] = (char)(value % 10) + 48;
      digitCount = digitCount + 1;
      value = value / 10;
    }
  }
  while (digitCount > 0) {
    digitCount = digitCount - 1;
    outputBuffer[outputPos] = digits[digitCount];
    outputPos = outputPos + 1;
  }
  outputBuffer[outputPos] = '\n';
  outputPos = outputPos + 1;
}

void addTree(int x, int y, long long delta) {
  int ix = x;
  while (ix <= tableSize) {
    int iy = y;
    while (iy <= tableSize) {
      fenwickTree[ix][iy] = fenwickTree[ix][iy] + delta;
      iy = iy + (iy & -iy);
    }
    ix = ix + (ix & -ix);
  }
}

long long prefixSum(int x, int y) {
  long long total = 0;
  int ix = x;
  while (ix > 0) {
    int iy = y;
    while (iy > 0) {
      total = total + fenwickTree[ix][iy];
      iy = iy - (iy & -iy);
    }
    ix = ix - (ix & -ix);
  }
  return total;
}

long long rangeSum(int x1, int y1, int x2, int y2) {
  return prefixSum(x2, y2) - prefixSum(x1 - 1, y2) - prefixSum(x2, y1 - 1) + prefixSum(x1 - 1, y1 - 1);
}

int main() {
  std::vector<char> inputBytes;
  inputBytes.reserve(1 << 20);
  char readBlock[readBlockBytes];
  size_t got = 0;
  while ((got = fread(readBlock, 1, sizeof(readBlock), stdin)) > 0)
    inputBytes.insert(inputBytes.end(), readBlock, readBlock + got);
  inputBytes.push_back('\0');
  const char* inputData = inputBytes.data();
  int inputLength = (int)inputBytes.size() - 1;
  int scanPos = 0;
  long long caseCount = nextInt(inputData, scanPos);
  for (long long caseIdx = 0; caseIdx < caseCount; caseIdx = caseIdx + 1) {
    tableSize = (int)nextInt(inputData, scanPos);
    for (int row = 0; row <= tableSize; row = row + 1) {
      memset(fenwickTree[row], 0, sizeof(long long) * (tableSize + 1));
      memset(currentMatrix[row], 0, sizeof(long long) * (tableSize + 1));
    }
    while (scanPos < inputLength) {
      char command = inputData[scanPos];
      if (command == 'S') {
        if (inputData[scanPos + 1] == 'E') {
          scanPos = scanPos + 3;
          int x = (int)nextInt(inputData, scanPos) + 1;
          int y = (int)nextInt(inputData, scanPos) + 1;
          long long value = nextInt(inputData, scanPos);
          long long delta = value - currentMatrix[x][y];
          currentMatrix[x][y] = value;
          addTree(x, y, delta);
        } else {
          scanPos = scanPos + 3;
          int x1 = (int)nextInt(inputData, scanPos) + 1;
          int y1 = (int)nextInt(inputData, scanPos) + 1;
          int x2 = (int)nextInt(inputData, scanPos) + 1;
          int y2 = (int)nextInt(inputData, scanPos) + 1;
          appendNumber(rangeSum(x1, y1, x2, y2));
        }
      } else if (command == 'E') {
        scanPos = scanPos + 3;
        appendNewline();
        break;
      } else {
        scanPos = scanPos + 1;
      }
    }
  }
  flushOutput();
  return 0;
}
