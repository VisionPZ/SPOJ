#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    char digits[32];
    int length = 0;
    do {
      int remainder = value % 3;
      if (remainder == 0) {
        digits[length++] = '0';
        value /= 3;
      } else if (remainder == 1) {
        digits[length++] = '+';
        value = (value - 1) / 3;
      } else {
        digits[length++] = '-';
        value = (value + 1) / 3;
      }
    } while (value != 0);
    for (int index = length - 1; index >= 0; index--) {
      std::putchar(digits[index]);
    }
    std::putchar('\n');
  }
  return 0;
}
