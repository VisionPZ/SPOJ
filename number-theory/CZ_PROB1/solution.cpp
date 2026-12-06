#include <cstdio>

static const int MAX_VALUE = 8000;
static const int MAX_PRIME_RANK = 500;
static const int INPUT_BLOCK = 1 << 16;
static const int OUTPUT_BLOCK = 1 << 16;

static unsigned char composite[MAX_VALUE + 1];
static int squarePrime[MAX_PRIME_RANK + 1];
static int partitionTwo[MAX_VALUE + 1];
static int partitionThree[MAX_VALUE + 1];

static char inputBuffer[INPUT_BLOCK];
static char outputBuffer[OUTPUT_BLOCK];
static int inputLength;
static int scanPos;
static int outputLength;

static int readInt() {
  while (scanPos < inputLength && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) ++scanPos;
  int value = 0;
  while (scanPos < inputLength && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
    value = value * 10 + (inputBuffer[scanPos] - '0');
    ++scanPos;
  }
  return value;
}

static void flushOutput() {
  if (outputLength > 0) {
    fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

static void writeInt(int value) {
  char digits[16];
  int digitCount = 0;
  do {
    digits[digitCount++] = char('0' + value % 10);
    value /= 10;
  } while (value > 0);
  if (outputLength + digitCount + 1 > OUTPUT_BLOCK) flushOutput();
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
  outputBuffer[outputLength++] = '\n';
}

static void buildSquarePrimes() {
  for (int value = 2; value * value <= MAX_VALUE; ++value)
    if (!composite[value])
      for (int multiple = value * value; multiple <= MAX_VALUE; multiple += value)
        composite[multiple] = 1;
  int primeRank = 0;
  for (int value = 2; value <= MAX_VALUE && primeRank < MAX_PRIME_RANK; ++value)
    if (!composite[value] && (value == 2 || value % 4 == 1))
      squarePrime[++primeRank] = value;
}

static void buildPartitions() {
  for (int total = 0; total <= MAX_VALUE; ++total) {
    partitionTwo[total] = total / 2 + 1;
    partitionThree[total] = partitionTwo[total] + (total >= 3 ? partitionThree[total - 3] : 0);
  }
}

int main() {
  inputLength = int(fread(inputBuffer, 1, INPUT_BLOCK - 1, stdin));
  buildSquarePrimes();
  buildPartitions();
  int queryCount = readInt();
  for (int query = 0; query < queryCount; ++query) {
    int primeRank = readInt();
    int largestPart = readInt();
    int total = squarePrime[primeRank];
    int answer = largestPart == 1 ? 1 : largestPart == 2 ? partitionTwo[total] : partitionThree[total];
    writeInt(answer);
  }
  flushOutput();
  return 0;
}
