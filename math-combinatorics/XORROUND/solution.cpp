#include <cstdio>

namespace {

constexpr int MAX_N = 500;
constexpr int MAX_WORDS = (MAX_N + 63) / 64;

int n;
int wordCount;
unsigned long long resultBits[MAX_WORDS];
unsigned long long baseBits[MAX_WORDS];
unsigned long long scratchBits[MAX_WORDS];
int values[MAX_N];

void clearBits(unsigned long long* bits) {
  for (int index = 0; index < wordCount; index++) bits[index] = 0;
}

void maskTail(unsigned long long* bits) {
  int tail = n & 63;
  if (tail != 0) bits[wordCount - 1] &= (1ULL << tail) - 1;
}

bool getBit(const unsigned long long* bits, int index) {
  return ((bits[index >> 6] >> (index & 63)) & 1ULL) != 0;
}

void shiftLeft(unsigned long long* destination, const unsigned long long* source,
               int shift) {
  int wordShift = shift >> 6;
  int bitShift = shift & 63;
  for (int index = 0; index < wordCount; index++) {
    int from = index - wordShift;
    unsigned long long value = 0;
    if (from >= 0) {
      value = source[from] << bitShift;
      if (bitShift != 0 && from >= 1) value |= source[from - 1] >> (64 - bitShift);
    }
    destination[index] = value;
  }
  maskTail(destination);
}

void shiftRight(unsigned long long* destination, const unsigned long long* source,
                int shift) {
  int wordShift = shift >> 6;
  int bitShift = shift & 63;
  for (int index = 0; index < wordCount; index++) {
    int from = index + wordShift;
    unsigned long long value = 0;
    if (from < wordCount) {
      value = source[from] >> bitShift;
      if (bitShift != 0 && from + 1 < wordCount) {
        value |= source[from + 1] << (64 - bitShift);
      }
    }
    destination[index] = value;
  }
  maskTail(destination);
}

void rotateXor(unsigned long long* accumulator, const unsigned long long* source,
               int shift) {
  shift %= n;
  if (shift == 0) {
    for (int index = 0; index < wordCount; index++) accumulator[index] ^= source[index];
    return;
  }
  unsigned long long left[MAX_WORDS];
  unsigned long long right[MAX_WORDS];
  shiftLeft(left, source, shift);
  shiftRight(right, source, n - shift);
  for (int index = 0; index < wordCount; index++) {
    accumulator[index] ^= left[index] | right[index];
  }
}

void multiply(unsigned long long* destination, const unsigned long long* left,
              const unsigned long long* right) {
  clearBits(destination);
  for (int bit = 0; bit < n; bit++) {
    if (getBit(right, bit)) rotateXor(destination, left, bit);
  }
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    long long rounds;
    if (std::scanf("%d %lld", &n, &rounds) != 2) return 0;
    wordCount = (n + 63) / 64;
    for (int index = 0; index < n; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
    }
    clearBits(resultBits);
    resultBits[0] = 1;
    clearBits(baseBits);
    baseBits[0] = 3;
    baseBits[(n - 1) >> 6] |= 1ULL << ((n - 1) & 63);
    long long exponent = rounds;
    while (exponent > 0) {
      if (exponent & 1) {
        multiply(scratchBits, resultBits, baseBits);
        for (int index = 0; index < wordCount; index++) resultBits[index] = scratchBits[index];
      }
      multiply(scratchBits, baseBits, baseBits);
      for (int index = 0; index < wordCount; index++) baseBits[index] = scratchBits[index];
      exponent >>= 1;
    }
    for (int index = 0; index < n; index++) {
      int value = 0;
      for (int bit = 0; bit < n; bit++) {
        if (getBit(resultBits, bit)) value ^= values[(index - bit + n) % n];
      }
      if (index > 0) std::printf(" ");
      std::printf("%d", value);
    }
    std::printf("\n");
  }
  return 0;
}
