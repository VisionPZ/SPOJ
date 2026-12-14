#include <cstdio>

static int firstFactorialMultiple(int value) {
  if (value <= 1) return 0;
  int remaining = value;
  int result = 0;
  for (int prime = 2; prime * prime <= remaining; ++prime) {
    if (remaining % prime != 0) continue;
    int exponent = 0;
    while (remaining % prime == 0) {
      remaining /= prime;
      ++exponent;
    }
    int low = 0;
    int high = prime * exponent;
    while (low < high) {
      const int middle = low + (high - low) / 2;
      int valuation = 0;
      for (int power = middle / prime; power > 0; power /= prime) {
        valuation += power;
      }
      if (valuation >= exponent) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    if (low > result) result = low;
  }
  if (remaining > 1 && remaining > result) result = remaining;
  return result;
}

int main() {
  int first = 0;
  int second = 0;
  while (std::scanf("%d %d", &first, &second) == 2) {
    const int fromFirst = firstFactorialMultiple(first);
    const int fromSecond = firstFactorialMultiple(second);
    std::printf("%d\n", fromSecond > fromFirst ? fromSecond - fromFirst : 0);
  }
  return 0;
}
