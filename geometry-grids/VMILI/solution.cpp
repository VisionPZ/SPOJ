#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

struct Point {
  int x;
  int y;
};

static bool lessPoint(const Point& a, const Point& b) {
  if (a.x != b.x) return a.x < b.x;
  return a.y < b.y;
}

static long long cross(const Point& origin, const Point& a, const Point& b) {
  return static_cast<long long>(a.x - origin.x) * (b.y - origin.y) -
         static_cast<long long>(a.y - origin.y) * (b.x - origin.x);
}

int main() {
  int poleCount;
  if (std::scanf("%d", &poleCount) != 1) return 0;
  std::vector<Point> poles(poleCount);
  for (int index = 0; index < poleCount; index++) {
    if (std::scanf("%d %d", &poles[index].x, &poles[index].y) != 2) return 0;
  }
  std::sort(poles.begin(), poles.end(), lessPoint);
  std::vector<char> alive(poleCount, 1);
  int fences = 0;
  while (true) {
    std::vector<int> order;
    order.reserve(poleCount);
    for (int index = 0; index < poleCount; index++) {
      if (alive[index]) order.push_back(index);
    }
    if (order.size() < 3) break;
    std::vector<int> hull;
    hull.reserve(order.size() + 1);
    for (int index : order) {
      while (hull.size() >= 2 &&
             cross(poles[hull[hull.size() - 2]], poles[hull.back()], poles[index]) <= 0) {
        hull.pop_back();
      }
      hull.push_back(index);
    }
    std::size_t lowerSize = hull.size();
    for (std::size_t position = order.size() - 1; position-- > 0;) {
      int index = order[position];
      while (hull.size() > lowerSize &&
             cross(poles[hull[hull.size() - 2]], poles[hull.back()], poles[index]) <= 0) {
        hull.pop_back();
      }
      hull.push_back(index);
    }
    hull.pop_back();
    if (hull.size() < 3) break;
    fences++;
    for (int index : hull) alive[index] = 0;
  }
  std::printf("%d\n", fences);
  return 0;
}
