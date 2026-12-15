#include <cstdio>
#include <cstring>

int main() {
  char square[64];
  while (std::scanf("%63s", square) == 1) {
    int length = static_cast<int>(std::strlen(square));
    int redTotal = 0;
    for (int index = 0; index < length; index++) {
      if (square[index] == 'R') redTotal++;
    }
    int best = redTotal;
    int greenBefore = 0;
    int redAfter = redTotal;
    for (int index = 0; index < length; index++) {
      if (square[index] == 'G') {
        greenBefore++;
      } else {
        redAfter--;
      }
      int cost = greenBefore + redAfter;
      if (cost < best) best = cost;
    }
    std::printf("%d\n", best);
  }
  return 0;
}
