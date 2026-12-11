#include <algorithm>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long rows, columns;
    if (std::scanf("%lld %lld", &rows, &columns) != 2) return 0;
    const long long layers = std::min((rows - 1) / 2, (columns - 1) / 2);
    rows -= 2 * layers;
    columns -= 2 * layers;
    char direction;
    if (rows == 1) {
      direction = 'R';
    } else if (columns == 1) {
      direction = 'D';
    } else if (rows == 2) {
      direction = 'L';
    } else {
      direction = 'U';
    }
    std::printf("%c\n", direction);
  }
  return 0;
}
