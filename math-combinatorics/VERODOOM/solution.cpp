#include <cstdio>

static void printAnswer(unsigned __int128 value) {
  char digits[48];
  int length = 0;
  do {
    digits[length++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  } while (value != 0);
  while (length > 0) std::putchar(digits[--length]);
  std::putchar('\n');
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long maximum;
    if (std::scanf("%lld", &maximum) != 1) return 0;
    unsigned __int128 n = static_cast<unsigned __int128>(maximum);
    printAnswer(n * (n + 1) * (n + 2) / 2);
  }
  return 0;
}
