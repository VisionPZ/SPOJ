#include <cstdio>

static unsigned long long commonDivisor(unsigned long long first,
                                        unsigned long long second) {
  while (second != 0) {
    unsigned long long remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  for (int index = 0; index < testCount; index++) {
    unsigned long long first;
    unsigned long long second;
    if (std::scanf("%llu %llu", &first, &second) != 2) return 0;
    unsigned long long divisor = commonDivisor(first, second);
    std::printf("%c\n", (divisor & (divisor - 1)) == 0 ? 'Y' : 'N');
  }
  return 0;
}
