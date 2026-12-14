#include <cstdio>

int main() {
  int boxCount;
  while (std::scanf("%d", &boxCount) == 1 && boxCount != -1) {
    long long stones[501];
    for (int index = 1; index <= boxCount; index++) {
      if (std::scanf("%lld", &stones[index]) != 1) return 0;
    }
    bool winnable = true;
    long long higherMoves = 0;
    for (int index = boxCount; index >= 1; index--) {
      if (stones[index] > index) winnable = false;
      long long total = stones[index] + higherMoves;
      if (total % index != 0) {
        winnable = false;
      } else {
        higherMoves += total / index;
      }
    }
    std::printf("%c\n", winnable ? 'S' : 'N');
  }
  return 0;
}
