#include <cstdio>
#include <string>

const long long modulus = 1000000007;
const int firstDigitValue = 48;

std::string inputData;

long long nextInt(const std::string& data, size_t& position) {
  while (position < data.size() && (data[position] < '0' || data[position] > '9')) {
    ++position;
  }
  long long number = 0;
  while (position < data.size() && data[position] >= '0' && data[position] <= '9') {
    number = number * 10 + (data[position] - firstDigitValue);
    ++position;
  }
  return number;
}

long long powMod(long long base, long long exponent) {
  long long result = 1;
  long long current = base % modulus;
  long long remaining = exponent;
  while (remaining > 0) {
    if (remaining & 1) {
      result = result * current % modulus;
    }
    current = current * current % modulus;
    remaining >>= 1;
  }
  return result;
}

int main() {
  char readBlock[1 << 16];
  size_t blockBytes;
  while ((blockBytes = std::fread(readBlock, 1, sizeof readBlock, stdin)) > 0) {
    inputData.append(readBlock, blockBytes);
  }

  size_t scanPos = 0;
  long long rows = nextInt(inputData, scanPos);
  long long columns = nextInt(inputData, scanPos);
  long long rookCount = nextInt(inputData, scanPos);

  long long smallerSide = rows < columns ? rows : columns;
  if (rookCount > smallerSide) {
    std::fputs("0\n", stdout);
    return 0;
  }

  long long numerator = 1;
  for (long long index = 0; index < rookCount; ++index) {
    numerator = numerator * (rows - index) % modulus;
    numerator = numerator * (columns - index) % modulus;
  }
  long long denominator = 1;
  for (long long factor = 1; factor <= rookCount; ++factor) {
    denominator = denominator * factor % modulus;
  }
  long long answer = numerator * powMod(denominator, modulus - 2) % modulus;
  std::printf("%lld\n", answer);
  return 0;
}
