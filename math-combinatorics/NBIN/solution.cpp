#include <cstdio>

int main() {
  const int LIMIT = 90;
  unsigned long long fib[LIMIT];
  fib[1] = 1;
  fib[2] = 1;
  for (int index = 3; index < LIMIT; index++) {
    fib[index] = fib[index - 1] + fib[index - 2];
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    unsigned long long value;
    if (std::scanf("%llu", &value) != 1) return 0;
    int positions[LIMIT];
    int count = 0;
    while (value > 0) {
      int index = 2;
      while (index + 1 < LIMIT && fib[index + 1] <= value) index++;
      positions[count++] = index - 2;
      value -= fib[index];
    }
    if (count == 0) {
      std::printf("0\n");
      continue;
    }
    int length = positions[0] + 1;
    for (int bit = length - 1; bit >= 0; bit--) {
      bool set = false;
      for (int term = 0; term < count; term++) {
        if (positions[term] == bit) {
          set = true;
          break;
        }
      }
      std::putchar(set ? '1' : '0');
    }
    std::putchar('\n');
  }
  return 0;
}
