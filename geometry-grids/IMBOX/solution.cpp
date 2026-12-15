#include <algorithm>
#include <climits>
#include <cstdio>
#include <vector>

struct Rectangle {
  long long x1;
  long long y1;
  long long x2;
  long long y2;
};

struct Event {
  long long x;
  int kind;
  int id;
};

int main() {
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  std::vector<Rectangle> rectangles(static_cast<size_t>(count));
  std::vector<long long> ys;
  ys.reserve(static_cast<size_t>(count));
  for (int i = 0; i < count; i++) {
    long long x1;
    long long y1;
    long long x2;
    long long y2;
    if (std::scanf("%lld %lld %lld %lld", &x1, &y1, &x2, &y2) != 4) return 0;
    if (x1 > x2) std::swap(x1, x2);
    if (y1 > y2) std::swap(y1, y2);
    rectangles[static_cast<size_t>(i)] = {x1, y1, x2, y2};
    ys.push_back(y1);
  }
  std::sort(ys.begin(), ys.end());
  ys.erase(std::unique(ys.begin(), ys.end()), ys.end());
  std::vector<Event> events;
  events.reserve(static_cast<size_t>(count) * 2);
  for (int i = 0; i < count; i++) {
    const Rectangle &rectangle = rectangles[static_cast<size_t>(i)];
    events.push_back({rectangle.x1, 1, i});
    events.push_back({rectangle.x2, 0, i});
  }
  std::sort(events.begin(), events.end(), [](const Event &a, const Event &b) {
    if (a.x != b.x) return a.x < b.x;
    return a.kind < b.kind;
  });
  int size = 1;
  while (size < static_cast<int>(ys.size())) size <<= 1;
  const long long none = LLONG_MIN;
  std::vector<long long> tree(static_cast<size_t>(size) * 2, none);
  std::vector<std::vector<long long>> stacks(ys.size());
  long long total = 0;
  for (const Event &event : events) {
    const Rectangle &rectangle = rectangles[static_cast<size_t>(event.id)];
    int position = static_cast<int>(
        std::lower_bound(ys.begin(), ys.end(), rectangle.y1) - ys.begin());
    if (event.kind == 1) {
      int left = size;
      int right = size + position + 1;
      long long best = none;
      while (left < right) {
        if (left & 1) {
          best = std::max(best, tree[static_cast<size_t>(left)]);
          left++;
        }
        if (right & 1) {
          right--;
          best = std::max(best, tree[static_cast<size_t>(right)]);
        }
        left >>= 1;
        right >>= 1;
      }
      if (best < rectangle.y2) {
        total += (rectangle.x2 - rectangle.x1) * (rectangle.y2 - rectangle.y1);
      }
      stacks[static_cast<size_t>(position)].push_back(rectangle.y2);
      int node = size + position;
      tree[static_cast<size_t>(node)] =
          stacks[static_cast<size_t>(position)].back();
      node >>= 1;
      while (node > 0) {
        tree[static_cast<size_t>(node)] = std::max(
            tree[static_cast<size_t>(node) * 2],
            tree[static_cast<size_t>(node) * 2 + 1]);
        node >>= 1;
      }
    } else {
      stacks[static_cast<size_t>(position)].pop_back();
      int node = size + position;
      if (stacks[static_cast<size_t>(position)].empty()) {
        tree[static_cast<size_t>(node)] = none;
      } else {
        tree[static_cast<size_t>(node)] =
            stacks[static_cast<size_t>(position)].back();
      }
      node >>= 1;
      while (node > 0) {
        tree[static_cast<size_t>(node)] = std::max(
            tree[static_cast<size_t>(node) * 2],
            tree[static_cast<size_t>(node) * 2 + 1]);
        node >>= 1;
      }
    }
  }
  std::printf("%lld\n", total);
  return 0;
}
