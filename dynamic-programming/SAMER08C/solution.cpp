#include <algorithm>
#include <cstdio>

int main() {
  while (true) {
    int rows = 0;
    int cols = 0;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    if (rows == 0 && cols == 0) break;
    long long bestTwoRowsBack = 0;
    long long bestPreviousRow = 0;
    for (int row = 0; row < rows; row++) {
      long long skipTwo = 0;
      long long skipOne = 0;
      for (int col = 0; col < cols; col++) {
        int candies = 0;
        if (std::scanf("%d", &candies) != 1) return 0;
        long long take = skipTwo + candies;
        long long skip = skipOne;
        long long current = std::max(take, skip);
        skipTwo = skipOne;
        skipOne = current;
      }
      long long takeRow = bestTwoRowsBack + skipOne;
      long long skipRow = bestPreviousRow;
      long long currentRow = std::max(takeRow, skipRow);
      bestTwoRowsBack = bestPreviousRow;
      bestPreviousRow = currentRow;
    }
    std::printf("%lld\n", bestPreviousRow);
  }
  return 0;
}
