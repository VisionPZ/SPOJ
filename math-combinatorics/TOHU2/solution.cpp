#include <cstdio>

int main() {
  int tests;
  if (std::scanf("%d", &tests) != 1) return 0;
  while (tests--) {
    char table[100] = {0};
    for (int line = 0; line < 99; line++) {
      int index;
      char symbol;
      if (std::scanf("%d %c", &index, &symbol) != 2) return 0;
      if (index >= 1 && index <= 99) table[index] = symbol;
    }
    bool same = true;
    for (int multiple = 9; multiple <= 81; multiple += 9) {
      if (table[multiple] != table[9]) same = false;
    }
    std::printf("%s\n", same ? "YES" : "NO");
  }
  return 0;
}
