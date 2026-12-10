#include <cstdio>
#include <cstdint>
#include <cctype>

const int64_t MOD = 98777;

static char inputBuffer[1 << 20];
static char outputBuffer[1 << 18];
static int64_t outputPos = 0;

int64_t modPow(int64_t base, int64_t exp, int64_t mod) {
  int64_t result = 1;
  base %= mod;
  while (exp > 0) {
    if (exp & 1) result = (result * base) % mod;
    base = (base * base) % mod;
    exp >>= 1;
  }
  return result;
}

void flushOutput() {
  fwrite(outputBuffer, 1, outputPos, stdout);
  outputPos = 0;
}

void writeInt(int64_t value) {
  if (outputPos + 20 > sizeof(outputBuffer)) flushOutput();
  if (value == 0) {
    outputBuffer[outputPos++] = '0';
    outputBuffer[outputPos++] = '\n';
    return;
  }
  char temp[20];
  int tempPos = 19;
  temp[tempPos--] = '\n';
  while (value > 0) {
    temp[tempPos--] = '0' + (value % 10);
    value /= 10;
  }
  int len = 19 - tempPos;
  for (int i = 0; i < len; i++) {
    outputBuffer[outputPos++] = temp[tempPos + 1 + i];
  }
}

int main() {
  size_t inputLen = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
  int64_t scanPos = 0;
  while (scanPos < (int64_t)inputLen && isspace(inputBuffer[scanPos])) scanPos++;
  int64_t testCases = 0;
  while (scanPos < (int64_t)inputLen && isdigit(inputBuffer[scanPos])) {
    testCases = testCases * 10 + (inputBuffer[scanPos] - '0');
    scanPos++;
  }
  for (int64_t caseIndex = 0; caseIndex < testCases; caseIndex++) {
    while (scanPos < (int64_t)inputLen && isspace(inputBuffer[scanPos])) scanPos++;
    int64_t n = 0;
    while (scanPos < (int64_t)inputLen && isdigit(inputBuffer[scanPos])) {
      n = n * 10 + (inputBuffer[scanPos] - '0');
      scanPos++;
    }
    int64_t exp = (n - 1) * (n - 1);
    int64_t answer = modPow(2, exp, MOD);
    writeInt(answer);
  }
  flushOutput();
  return 0;
}