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
  if (c == -1) return -1;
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

constexpr int maximumValue = 50000;
constexpr int modulus = 1000000007;
bool composite[maximumValue + 1];
int primes[maximumValue + 1];
int primeCount = 0;

int main() {
  for (int value = 2; value <= maximumValue; value++) {
    if (composite[value]) continue;
    primes[primeCount++] = value;
    for (int multiple = value + value; multiple <= maximumValue; multiple += value)
      composite[multiple] = true;
  }
  int caseCount = fastio::readInt();
  if (caseCount < 0) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int value = fastio::readInt();
    if (value < 0) value = 0;
    long long answer = 1;
    for (int index = 0; index < primeCount && primes[index] <= value; index++) {
      int prime = primes[index];
      long long exponent = 0;
      for (long long power = prime; power <= value; power *= prime)
        exponent += value / power;
      answer = answer * ((exponent + 1) % modulus) % modulus;
    }
    fastio::writeInt(static_cast<int>(answer));
    fastio::writeChar('\n');
  }
  fastio::flush();
  return 0;
}
