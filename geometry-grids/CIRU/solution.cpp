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
  input.reserve(n > 0 ? n : 0);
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
  const double twoPi = 6.283185307179586476925286766559;
  double area = 0.0;
  std::vector<std::pair<double, double> > intervals;
  std::vector<std::pair<double, double> > pieces;
  for (std::size_t i = 0; i < circles.size(); i++) {
    intervals.clear();
    double ri = static_cast<double>(circles[i].r);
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
      double d = std::sqrt(static_cast<double>(d2));
      double rj = static_cast<double>(circles[j].r);
      double cosine = (static_cast<double>(d2) + ri * ri - rj * rj) / (2.0 * d * ri);
      if (cosine > 1.0) cosine = 1.0;
      if (cosine < -1.0) cosine = -1.0;
      double alpha = std::acos(cosine);
      double theta = std::atan2(static_cast<double>(dy), static_cast<double>(dx));
      double start = std::fmod(theta - alpha, twoPi);
      if (start < 0.0) start += twoPi;
      intervals.push_back(std::make_pair(start, start + 2.0 * alpha));
    }
    pieces.clear();
    pieces.reserve(intervals.size() * 2);
    for (std::size_t k = 0; k < intervals.size(); k++) {
      double left = intervals[k].first;
      double right = intervals[k].second;
      if (right <= twoPi) {
        pieces.push_back(std::make_pair(left, right));
      } else {
        pieces.push_back(std::make_pair(left, twoPi));
        pieces.push_back(std::make_pair(0.0, right - twoPi));
      }
    }
    std::sort(pieces.begin(), pieces.end());
    double cx = static_cast<double>(circles[i].x);
    double cy = static_cast<double>(circles[i].y);
    double covered = 0.0;
    for (std::size_t k = 0; k < pieces.size(); k++) {
      double left = pieces[k].first;
      double right = pieces[k].second;
      if (left > covered) {
        area += 0.5 * (ri * ri * (left - covered) +
                       cx * ri * (std::sin(left) - std::sin(covered)) -
                       cy * ri * (std::cos(left) - std::cos(covered)));
      }
      if (right > covered) covered = right;
    }
    if (covered < twoPi) {
      area += 0.5 * (ri * ri * (twoPi - covered) +
                     cx * ri * (std::sin(twoPi) - std::sin(covered)) -
                     cy * ri * (std::cos(twoPi) - std::cos(covered)));
    }
  }
  if (area < 0.0) area = 0.0;
  std::printf("%.3f\n", area);
  return 0;
}
