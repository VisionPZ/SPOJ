#include <algorithm>
#include <cmath>
#include <cstdio>
#include <utility>
#include <vector>

struct Circle {
  long long x;
  long long y;
  long long r;
};

int main() {
  int n = 0;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<Circle> input;
  input.reserve(n > 0 ? static_cast<std::size_t>(n) : 0);
  for (int i = 0; i < n; i++) {
    Circle c;
    if (std::scanf("%lld %lld %lld", &c.x, &c.y, &c.r) != 3) return 0;
    if (c.r > 0) input.push_back(c);
  }
  std::sort(input.begin(), input.end(), [](const Circle &a, const Circle &b) {
    if (a.x != b.x) return a.x < b.x;
    if (a.y != b.y) return a.y < b.y;
    return a.r < b.r;
  });
  input.erase(std::unique(input.begin(), input.end(),
                          [](const Circle &a, const Circle &b) {
                            return a.x == b.x && a.y == b.y && a.r == b.r;
                          }),
              input.end());
  std::vector<Circle> circles;
  circles.reserve(input.size());
  for (std::size_t i = 0; i < input.size(); i++) {
    bool contained = false;
    for (std::size_t j = 0; j < input.size() && !contained; j++) {
      if (i == j) continue;
      if (input[j].r < input[i].r) continue;
      long long dx = input[j].x - input[i].x;
      long long dy = input[j].y - input[i].y;
      long long gap = input[j].r - input[i].r;
      if (dx * dx + dy * dy <= gap * gap) contained = true;
    }
    if (!contained) circles.push_back(input[i]);
  }
  const long double twoPi =
      6.2831853071795864769252867665590057683943387987502116419498891846L;
  long double area = 0.0L;
  std::vector<std::pair<long double, long double> > intervals;
  std::vector<std::pair<long double, long double> > pieces;
  for (std::size_t i = 0; i < circles.size(); i++) {
    intervals.clear();
    long double ri = static_cast<long double>(circles[i].r);
    for (std::size_t j = 0; j < circles.size(); j++) {
      if (i == j) continue;
      long long dx = circles[j].x - circles[i].x;
      long long dy = circles[j].y - circles[i].y;
      long long d2 = dx * dx + dy * dy;
      long long reach = circles[i].r + circles[j].r;
      if (d2 >= reach * reach) continue;
      if (d2 == 0) continue;
      long long gap = circles[j].r - circles[i].r;
      if (gap >= 0 && d2 <= gap * gap) continue;
      long double d = std::sqrt(static_cast<long double>(d2));
      long double rj = static_cast<long double>(circles[j].r);
      long double cosine =
          (static_cast<long double>(d2) + ri * ri - rj * rj) / (2.0L * d * ri);
      if (cosine > 1.0L) cosine = 1.0L;
      if (cosine < -1.0L) cosine = -1.0L;
      long double alpha = std::acos(cosine);
      long double theta = std::atan2(static_cast<long double>(dy),
                                    static_cast<long double>(dx));
      long double start = std::fmod(theta - alpha, twoPi);
      if (start < 0.0L) start += twoPi;
      intervals.push_back(std::make_pair(start, start + 2.0L * alpha));
    }
    pieces.clear();
    pieces.reserve(intervals.size() * 2);
    for (std::size_t k = 0; k < intervals.size(); k++) {
      long double left = intervals[k].first;
      long double right = intervals[k].second;
      if (right <= twoPi) {
        pieces.push_back(std::make_pair(left, right));
      } else {
        pieces.push_back(std::make_pair(left, twoPi));
        pieces.push_back(std::make_pair(0.0L, right - twoPi));
      }
    }
    std::sort(pieces.begin(), pieces.end());
    long double cx = static_cast<long double>(circles[i].x);
    long double cy = static_cast<long double>(circles[i].y);
    long double covered = 0.0L;
    for (std::size_t k = 0; k < pieces.size(); k++) {
      long double left = pieces[k].first;
      long double right = pieces[k].second;
      if (left > covered) {
        area += 0.5L * (ri * ri * (left - covered) +
                       cx * ri * (std::sin(left) - std::sin(covered)) -
                       cy * ri * (std::cos(left) - std::cos(covered)));
      }
      if (right > covered) covered = right;
    }
    if (covered < twoPi) {
      area += 0.5L * (ri * ri * (twoPi - covered) +
                     cx * ri * (std::sin(twoPi) - std::sin(covered)) -
                     cy * ri * (std::cos(twoPi) - std::cos(covered)));
    }
  }
  if (area < 0.0L) area = 0.0L;
  std::printf("%.5Lf\n", area);
  return 0;
}
