#include <cmath>
#include <cstdio>
#include <vector>

struct Point {
  long long x;
  long long y;
};

struct Circle {
  int kind;
  int first;
  int second;
  int third;
};

static long long cross(const Point& a, const Point& b, const Point& c) {
  return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
}

static long long dist2(const Point& a, const Point& b) {
  long long dx = a.x - b.x;
  long long dy = a.y - b.y;
  return dx * dx + dy * dy;
}

static __int128 incircle(const Point& a, const Point& b, const Point& c, const Point& d) {
  __int128 ax = a.x - d.x;
  __int128 ay = a.y - d.y;
  __int128 bx = b.x - d.x;
  __int128 by = b.y - d.y;
  __int128 cx = c.x - d.x;
  __int128 cy = c.y - d.y;
  return (ax * ax + ay * ay) * (bx * cy - by * cx)
       - (bx * bx + by * by) * (ax * cy - ay * cx)
       + (cx * cx + cy * cy) * (ax * by - ay * bx);
}

static bool inside(const Circle& circle, const Point& point, const std::vector<Point>& points) {
  if (circle.kind == 0) {
    const Point& a = points[circle.first];
    return a.x == point.x && a.y == point.y;
  }
  if (circle.kind == 1) {
    const Point& a = points[circle.first];
    const Point& b = points[circle.second];
    return (point.x - a.x) * (point.x - b.x) + (point.y - a.y) * (point.y - b.y) <= 0;
  }
  const Point& a = points[circle.first];
  const Point& b = points[circle.second];
  const Point& c = points[circle.third];
  long long orientation = cross(a, b, c);
  __int128 determinant = incircle(a, b, c, point);
  return determinant * orientation >= 0;
}

int main() {
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  if (count <= 0) {
    std::printf("0.00\n");
    return 0;
  }
  std::vector<Point> points(static_cast<size_t>(count));
  for (int index = 0; index < count; index++) {
    if (std::scanf("%lld %lld", &points[index].x, &points[index].y) != 2) return 0;
  }
  Circle circle{0, 0, 0, 0};
  for (int i = 1; i < count; i++) {
    if (inside(circle, points[i], points)) continue;
    circle = Circle{0, i, 0, 0};
    for (int j = 0; j < i; j++) {
      if (inside(circle, points[j], points)) continue;
      circle = Circle{1, i, j, 0};
      for (int k = 0; k < j; k++) {
        if (inside(circle, points[k], points)) continue;
        if (cross(points[i], points[j], points[k]) == 0) {
          long long dIJ = dist2(points[i], points[j]);
          long long dIK = dist2(points[i], points[k]);
          long long dJK = dist2(points[j], points[k]);
          if (dIJ >= dIK && dIJ >= dJK) {
            circle = Circle{1, i, j, 0};
          } else if (dIK >= dJK) {
            circle = Circle{1, i, k, 0};
          } else {
            circle = Circle{1, j, k, 0};
          }
        } else {
          circle = Circle{2, i, j, k};
        }
      }
    }
  }
  double diameter = 0.0;
  if (circle.kind == 1) {
    diameter = std::sqrt(static_cast<double>(dist2(points[circle.first], points[circle.second])));
  } else if (circle.kind == 2) {
    const Point& a = points[circle.first];
    const Point& b = points[circle.second];
    const Point& c = points[circle.third];
    long long m1 = dist2(a, b);
    long long m2 = dist2(a, c);
    long long m3 = dist2(b, c);
    long long area = cross(a, b, c);
    long long numerator = m1 * m2 * m3;
    long long denominator = area * area;
    diameter = std::sqrt(static_cast<double>(numerator) / static_cast<double>(denominator));
  }
  std::printf("%.2f\n", diameter);
  return 0;
}
