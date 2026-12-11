#include <cstdio>

static long long greatestCommonDivisor(long long first, long long second) {
  while (second) {
    const long long rest = first % second;
    first = second;
    second = rest;
  }
  return first;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char token[64];
  while (caseCount--) {
    if (std::scanf("%63s", token) != 1) return 0;
    long long whole = 0;
    int position = 0;
    while (token[position] >= '0' && token[position] <= '9') {
      whole = whole * 10 + (token[position] - '0');
      position++;
    }
    long long fraction = 0;
    int digits = 0;
    if (token[position] == '.') {
      position++;
      while (token[position] >= '0' && token[position] <= '9') {
        fraction = fraction * 10 + (token[position] - '0');
        digits++;
        position++;
      }
    }
    while (digits < 4) {
      fraction *= 10;
      digits++;
    }
    const long long numerator = whole * 10000 + fraction;
    const long long denominator = 10000;
    std::printf("%lld\n", denominator / greatestCommonDivisor(numerator, denominator));
  }
  return 0;
}
