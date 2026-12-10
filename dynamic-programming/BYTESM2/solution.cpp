#include <algorithm>
#include <cstdio>

static const int maxWidth = 100;

static int row[maxWidth];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int height, width;
    if (std::scanf("%d %d", &height, &width) != 2) return 0;
    int previous[maxWidth] = {};
    for (int y = 0; y < height; y++) {
      for (int x = 0; x < width; x++) {
        if (std::scanf("%d", &row[x]) != 1) return 0;
        int best = previous[x];
        if (x > 0) best = std::max(best, previous[x - 1]);
        if (x + 1 < width) best = std::max(best, previous[x + 1]);
        row[x] += best;
      }
      for (int x = 0; x < width; x++) previous[x] = row[x];
    }
    int answer = 0;
    for (int x = 0; x < width; x++) answer = std::max(answer, previous[x]);
    std::printf("%d\n", answer);
  }
  return 0;
}
