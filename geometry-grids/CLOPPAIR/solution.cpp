#include <algorithm>
#include <cmath>
#include <cstdio>
#include <set>
#include <utility>
#include <vector>

struct Point {
  long long x;
  long long y;
  int index;
};

static long long squaredDistance(const Point &first, const Point &second) {
  const long long dx = first.x - second.x;
  const long long dy = first.y - second.y;
  return dx * dx + dy * dy;
}

int main() {
  int pointCount;
  if (std::scanf("%d", &pointCount) != 1) return 0;
  std::vector<Point> points(pointCount);
  for (int index = 0; index < pointCount; index++) {
    if (std::scanf("%lld %lld", &points[index].x, &points[index].y) != 2) return 0;
    points[index].index = index;
  }
  std::sort(points.begin(), points.end(), [](const Point &first, const Point &second) {
    if (first.x != second.x) return first.x < second.x;
    return first.y < second.y;
  });
  std::set<std::pair<long long, int>> active;
  long long best = -1;
  int bestFirst = -1;
  int bestSecond = -1;
  int left = 0;
  for (int index = 0; index < pointCount; index++) {
    if (best >= 0) {
      while (left < index) {
        const long long dx = points[index].x - points[left].x;
        if (dx * dx <= best) break;
        active.erase({points[left].y, left});
        left++;
      }
    }
    long long window = 0;
    if (best >= 0) {
      window = static_cast<long long>(std::sqrt(static_cast<double>(best))) + 1;
    }
    for (auto entry = (best >= 0 ? active.lower_bound({points[index].y - window, -1})
                                : active.begin());
         entry != active.end() && (best < 0 || entry->first <= points[index].y + window);
         ++entry) {
      const long long candidate = squaredDistance(points[index], points[entry->second]);
      if (best < 0 || candidate < best) {
        best = candidate;
        bestFirst = std::min(points[index].index, points[entry->second].index);
        bestSecond = std::max(points[index].index, points[entry->second].index);
      }
    }
    active.insert({points[index].y, index});
  }
  std::printf("%d %d %.6f\n", bestFirst, bestSecond,
              std::sqrt(static_cast<double>(best)));
  return 0;
}
