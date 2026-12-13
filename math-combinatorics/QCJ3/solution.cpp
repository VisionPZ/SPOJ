#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int size;
    if (std::scanf("%d", &size) != 1) return 0;
    int nimSum = 0;
    for (int square = 1; square <= size; square++) {
      int coins;
      if (std::scanf("%d", &coins) != 1) return 0;
      if (coins & 1) nimSum ^= square;
    }
    std::printf("%s\n", nimSum == 0 ? "Hanks Wins" : "Tom Wins");
  }
  return 0;
}
