#include <cstdio>

namespace {

long long cellValue(long long size, long long row, long long column) {
  long long diagonal = row + column;
  long long start;
  if (diagonal < size) {
    start = diagonal * (diagonal + 1) / 2 + 1;
  } else {
    start = size * size -
            (2 * size - diagonal) * (2 * size - 1 - diagonal) / 2 + 1;
  }
  if (diagonal % 2 == 0) {
    long long highestRow = diagonal < size ? diagonal : size - 1;
    return start + (highestRow - row);
  }
  long long lowestRow = diagonal < size ? 0 : diagonal - (size - 1);
  return start + (row - lowestRow);
}

}

int main() {
  long long size;
  long long jumpCount;
  if (std::scanf("%lld %lld", &size, &jumpCount) != 2) return 0;
  long long row = 0;
  long long column = 0;
  long long total = cellValue(size, row, column);
  for (long long jump = 0; jump < jumpCount; jump++) {
    char direction;
    if (std::scanf(" %c", &direction) != 1) return 0;
    if (direction == 'U') {
      row--;
    } else if (direction == 'D') {
      row++;
    } else if (direction == 'L') {
      column--;
    } else {
      column++;
    }
    total += cellValue(size, row, column);
  }
  std::printf("%lld\n", total);
  return 0;
}
