#include <cstdio>

namespace {

constexpr int kMaxSize = 1000000;
constexpr int kBufferBytes = 1 << 16;

int fenwick[kMaxSize + 2];
int sizeLimit;

void addPosition(int position) {
  for (; position <= sizeLimit; position += position & -position) {
    fenwick[position] += 1;
  }
}

int prefixCount(int position) {
  int total = 0;
  for (; position > 0; position -= position & -position) {
    total += fenwick[position];
  }
  return total;
}

int findByRank(int rank) {
  int position = 0;
  int remaining = rank;
  int step = 1;
  while (step <= sizeLimit) step <<= 1;
  for (step >>= 1; step > 0; step >>= 1) {
    int candidate = position + step;
    if (candidate <= sizeLimit && fenwick[candidate] < remaining) {
      position = candidate;
      remaining -= fenwick[candidate];
    }
  }
  return position + 1;
}

char inputBuffer[kBufferBytes];
int inputPosition;
int inputLength;

int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(fread(inputBuffer, 1, kBufferBytes, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

int nextInt() {
  int value = 0;
  int digit = nextChar();
  while (digit < '0' || digit > '9') {
    if (digit < 0) return -1;
    digit = nextChar();
  }
  while (digit >= '0' && digit <= '9') {
    value = value * 10 + (digit - '0');
    digit = nextChar();
  }
  return value;
}

char outputBuffer[kBufferBytes];
int outputLength;

void flushOutput() {
  if (outputLength > 0) {
    fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void writeInt(int value) {
  if (outputLength > kBufferBytes - 16) flushOutput();
  if (value < 0) {
    outputBuffer[outputLength++] = '-';
    value = -value;
  }
  char digits[12];
  int digitCount = 0;
  do {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (digitCount > 0) {
    outputBuffer[outputLength++] = digits[--digitCount];
  }
  outputBuffer[outputLength++] = '\n';
}

}

int main() {
  int arraySize = nextInt();
  int queryCount = nextInt();
  if (arraySize < 1 || queryCount < 1) return 0;
  sizeLimit = arraySize;
  for (int query = 0; query < queryCount; query++) {
    int type = nextInt();
    int argument = nextInt();
    if (type == 1) {
      addPosition(argument);
    } else {
      int rank = prefixCount(argument - 1) + 1;
      int position = findByRank(rank);
      writeInt(position <= arraySize ? position : -1);
    }
  }
  flushOutput();
  return 0;
}
