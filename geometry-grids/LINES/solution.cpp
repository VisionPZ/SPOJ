#include <cstdio>
#include <numeric>
#include <unordered_set>
#include <vector>

int main() {
  for (;;) {
    int pointCount = 0;
    if (std::scanf("%d", &pointCount) != 1) return 0;
    if (pointCount == 0) break;
    std::vector<int> xs(static_cast<size_t>(pointCount));
    std::vector<int> ys(static_cast<size_t>(pointCount));
    for (int index = 0; index < pointCount; index++) {
      if (std::scanf("%d %d", &xs[static_cast<size_t>(index)],
                     &ys[static_cast<size_t>(index)]) != 2) {
        return 0;
      }
    }
    std::unordered_set<long long> slopes;
    slopes.reserve(static_cast<size_t>(pointCount) * static_cast<size_t>(pointCount));
    for (int first = 0; first < pointCount; first++) {
      for (int second = first + 1; second < pointCount; second++) {
        int dx = xs[static_cast<size_t>(second)] - xs[static_cast<size_t>(first)];
        int dy = ys[static_cast<size_t>(second)] - ys[static_cast<size_t>(first)];
        int divisor = std::gcd(dx, dy);
        if (dx < 0 || (dx == 0 && dy < 0)) {
          dx = -dx;
          dy = -dy;
        }
        if (divisor != 0) {
          dx /= divisor;
          dy /= divisor;
        }
        slopes.insert((static_cast<long long>(dx + 2000) << 16) |
                      static_cast<long long>(dy + 2000));
      }
    }
    std::printf("%zu\n", slopes.size());
  }
  return 0;
}
