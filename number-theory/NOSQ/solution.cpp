#include <cstdio>

int main() {
  const int limit = 100000;
  static bool squareFree[limit + 1];
  for (int value = 1; value <= limit; value++) squareFree[value] = true;
  for (int base = 2; base * base <= limit; base++) {
    const int square = base * base;
    for (int multiple = square; multiple <= limit; multiple += square)
      squareFree[multiple] = false;
  }
  static int prefix[10][limit + 1];
  for (int value = 1; value <= limit; value++) {
    int rest = value;
    int mask = 0;
    while (rest > 0) {
      mask |= 1 << (rest % 10);
      rest /= 10;
    }
    for (int digit = 0; digit < 10; digit++) {
      prefix[digit][value] = prefix[digit][value - 1] +
                             ((squareFree[value] && ((mask >> digit) & 1)) ? 1 : 0);
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int low, high, digit;
    if (std::scanf("%d %d %d", &low, &high, &digit) != 3) return 0;
    std::printf("%d\n", prefix[digit][high] - prefix[digit][low - 1]);
  }
  return 0;
}
