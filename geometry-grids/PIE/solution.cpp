#include <algorithm>
#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static double areas[10000];
  while (caseCount--) {
    int pieCount, friendCount;
    if (std::scanf("%d %d", &pieCount, &friendCount) != 2) return 0;
    double highest = 0;
    for (int index = 0; index < pieCount; index++) {
      int radius;
      if (std::scanf("%d", &radius) != 1) return 0;
      areas[index] = std::acos(-1.0) * radius * radius;
      highest = std::max(highest, areas[index]);
    }
    const int piecesNeeded = friendCount + 1;
    double low = 0;
    double high = highest;
    for (int iteration = 0; iteration < 100; iteration++) {
      const double middle = (low + high) / 2;
      int pieces = 0;
      for (int index = 0; index < pieCount && pieces < piecesNeeded; index++) {
        const double available = areas[index] / middle;
        pieces += available >= piecesNeeded ? piecesNeeded : static_cast<int>(available);
      }
      if (pieces >= piecesNeeded) {
        low = middle;
      } else {
        high = middle;
      }
    }
    std::printf("%.4f\n", low);
  }
  return 0;
}
