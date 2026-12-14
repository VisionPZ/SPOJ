#include <algorithm>
#include <cstdio>

int main() {
  int scenarioCount;
  if (std::scanf("%d", &scenarioCount) != 1) return 0;
  while (scenarioCount--) {
    int length, towerCount;
    if (std::scanf("%d %d", &length, &towerCount) != 2) return 0;
    long long delta[1002] = {};
    for (int index = 0; index < towerCount; index++) {
      int center, radius;
      long long damage;
      if (std::scanf("%d %d %lld", &center, &radius, &damage) != 3) return 0;
      const int first = std::max(1, center - radius);
      const int last = std::min(length, center + radius);
      if (first <= last) {
        delta[first] += damage;
        delta[last + 1] -= damage;
      }
    }
    long long cumulative[1002] = {};
    long long perCell = 0;
    for (int cell = 1; cell <= length; cell++) {
      perCell += delta[cell];
      cumulative[cell] = cumulative[cell - 1] + perCell;
    }
    int bloonCount;
    if (std::scanf("%d", &bloonCount) != 1) return 0;
    for (int index = 0; index < bloonCount; index++) {
      long long hitPoints;
      if (std::scanf("%lld", &hitPoints) != 1) return 0;
      int low = 1;
      int high = length;
      int reached = 0;
      while (low <= high) {
        const int middle = (low + high) / 2;
        if (cumulative[middle] >= hitPoints) {
          reached = middle;
          high = middle - 1;
        } else {
          low = middle + 1;
        }
      }
      if (reached == 0) {
        std::printf("Bloon leakage\n");
      } else {
        std::printf("%d\n", reached);
      }
    }
  }
  return 0;
}
