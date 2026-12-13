#include <cstdio>

namespace {
char inputBuffer[1 << 20];
char outputBuffer[1 << 20];
}

int main() {
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  std::setvbuf(stdout, outputBuffer, _IOFBF, sizeof outputBuffer);
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    unsigned long long value;
    if (std::scanf("%llu", &value) != 1) return 0;
    unsigned long long bar = 1;
    int topExponent = 0;
    while (bar < value) {
      bar <<= 1;
      topExponent++;
    }
    int trailingZeros = 0;
    unsigned long long rest = value;
    while (rest > 1 && rest % 2 == 0) {
      rest >>= 1;
      trailingZeros++;
    }
    std::printf("%llu %d\n", bar, topExponent - trailingZeros);
  }
  return 0;
}
