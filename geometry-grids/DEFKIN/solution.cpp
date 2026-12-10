#include <algorithm>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int width, height, towerCount;
    if (std::scanf("%d %d %d", &width, &height, &towerCount) != 3) return 0;
    static int xs[40002], ys[40002];
    xs[0] = 0;
    xs[1] = width + 1;
    ys[0] = 0;
    ys[1] = height + 1;
    for (int index = 0; index < towerCount; index++) {
      if (std::scanf("%d %d", &xs[index + 2], &ys[index + 2]) != 2) return 0;
    }
    std::sort(xs, xs + towerCount + 2);
    std::sort(ys, ys + towerCount + 2);
    int bestWidth = 0;
    int bestHeight = 0;
    for (int index = 1; index < towerCount + 2; index++) {
      bestWidth = std::max(bestWidth, xs[index] - xs[index - 1] - 1);
      bestHeight = std::max(bestHeight, ys[index] - ys[index - 1] - 1);
    }
    std::printf("%lld\n", static_cast<long long>(bestWidth) * bestHeight);
  }
  return 0;
}
