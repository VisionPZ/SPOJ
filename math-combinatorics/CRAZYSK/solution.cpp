#include <cstdio>

typedef unsigned __int128 u128;

static u128 parseU128(const char *text) {
  u128 value = 0;
  for (int index = 0; text[index] != '\0'; ++index) {
    value = value * 10 + (u128)(text[index] - '0');
  }
  return value;
}

static void printU128(u128 value) {
  char digits[64];
  int count = 0;
  if (value == 0) {
    digits[count++] = '0';
  }
  while (value > 0) {
    digits[count++] = (char)('0' + (int)(value % 10));
    value /= 10;
  }
  while (count > 0) {
    putchar(digits[--count]);
  }
}

int main() {
  int testCount = 0;
  if (scanf("%d", &testCount) != 1) {
    return 0;
  }
  char buffer[64];
  for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
    if (scanf("%63s", buffer) != 1) {
      return 0;
    }
    u128 items = parseU128(buffer);
    if (scanf("%63s", buffer) != 1) {
      return 0;
    }
    u128 cards = parseU128(buffer);
    u128 extraItems = (items - 1) / (cards - 1);
    printU128(items + extraItems);
    putchar('\n');
  }
  return 0;
}
