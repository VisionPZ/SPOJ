#include <algorithm>
#include <cstdio>
#include <deque>
#include <vector>

struct Plot {
  int width;
  int length;
};

struct Line {
  long long slope;
  long long intercept;
};

long long valueAt(const Line& line, long long x) {
  return line.slope * x + line.intercept;
}

bool redundant(const Line& first, const Line& second, const Line& third) {
  return (__int128)(second.intercept - first.intercept) *
             (second.slope - third.slope) >=
         (__int128)(third.intercept - second.intercept) *
             (first.slope - second.slope);
}

int main() {
  int plotCount;
  if (std::scanf("%d", &plotCount) != 1) return 0;
  std::vector<Plot> plots(plotCount);
  for (int index = 0; index < plotCount; index++) {
    if (std::scanf("%d %d", &plots[index].width, &plots[index].length) != 2)
      return 0;
  }
  std::sort(plots.begin(), plots.end(), [](const Plot& left, const Plot& right) {
    if (left.width != right.width) return left.width > right.width;
    return left.length > right.length;
  });
  std::vector<Plot> stair;
  stair.reserve(plotCount);
  int longest = 0;
  for (const Plot& plot : plots) {
    if (plot.length > longest) {
      longest = plot.length;
      stair.push_back(plot);
    }
  }
  std::reverse(stair.begin(), stair.end());
  int count = (int)stair.size();
  std::vector<long long> best(count + 1, 0);
  std::deque<Line> hull;
  hull.push_back(Line{stair[0].length, 0});
  for (int index = 1; index <= count; index++) {
    long long x = stair[index - 1].width;
    while (hull.size() >= 2 && valueAt(hull[1], x) <= valueAt(hull[0], x))
      hull.pop_front();
    best[index] = valueAt(hull[0], x);
    if (index < count) {
      Line next{stair[index].length, best[index]};
      while (hull.size() >= 2 &&
             redundant(hull[hull.size() - 2], hull.back(), next))
        hull.pop_back();
      hull.push_back(next);
    }
  }
  std::printf("%lld\n", best[count]);
  return 0;
}
