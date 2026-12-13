#include <algorithm>
#include <cstdio>
#include <numeric>
#include <utility>
#include <vector>

namespace {

struct Point {
  int x;
  int y;
  int dp;
};

class MaxFenwick {
 public:
  MaxFenwick() = default;

  explicit MaxFenwick(int size) : tree_(static_cast<std::size_t>(size) + 1, 0) {}

  void raise(int position, int value) {
    int limit = static_cast<int>(tree_.size());
    for (int index = position; index < limit; index += index & -index) {
      if (tree_[index] == 0) {
        touched_.push_back(index);
      }
      if (value > tree_[index]) {
        tree_[index] = value;
      }
    }
  }

  int prefixMax(int position) const {
    int best = 0;
    for (int index = position; index > 0; index -= index & -index) {
      if (tree_[index] > best) {
        best = tree_[index];
      }
    }
    return best;
  }

  void reset() {
    for (int index : touched_) {
      tree_[index] = 0;
    }
    touched_.clear();
  }

 private:
  std::vector<int> tree_;
  std::vector<int> touched_;
};

class Solver {
 public:
  explicit Solver(std::vector<Point> points) : points_(std::move(points)) {}

  int run() {
    if (points_.empty()) {
      return 0;
    }
    std::vector<int> yValues;
    yValues.reserve(points_.size());
    for (const Point& point : points_) {
      yValues.push_back(point.y);
    }
    std::sort(yValues.begin(), yValues.end());
    yValues.erase(std::unique(yValues.begin(), yValues.end()), yValues.end());
    for (Point& point : points_) {
      point.y = static_cast<int>(
                    std::lower_bound(yValues.begin(), yValues.end(), point.y) -
                    yValues.begin()) +
                1;
      point.dp = 1;
    }
    fenwick_ = MaxFenwick(static_cast<int>(yValues.size()));
    solve(0, static_cast<int>(points_.size()));
    int best = 0;
    for (const Point& point : points_) {
      best = std::max(best, point.dp);
    }
    return best;
  }

 private:
  void solve(int left, int right) {
    if (right - left <= 1) {
      return;
    }
    int middle = left + (right - left) / 2;
    solve(left, middle);
    std::vector<int> leftOrder(static_cast<std::size_t>(middle - left));
    std::iota(leftOrder.begin(), leftOrder.end(), left);
    std::vector<int> rightOrder(static_cast<std::size_t>(right - middle));
    std::iota(rightOrder.begin(), rightOrder.end(), middle);
    auto byX = [this](int first, int second) {
      return points_[first].x < points_[second].x;
    };
    std::sort(leftOrder.begin(), leftOrder.end(), byX);
    std::sort(rightOrder.begin(), rightOrder.end(), byX);
    std::size_t leftCursor = 0;
    for (int rightIndex : rightOrder) {
      Point& target = points_[rightIndex];
      while (leftCursor < leftOrder.size() &&
             points_[leftOrder[leftCursor]].x < target.x) {
        const Point& source = points_[leftOrder[leftCursor]];
        fenwick_.raise(source.y, source.dp);
        leftCursor++;
      }
      int best = fenwick_.prefixMax(target.y - 1);
      if (best + 1 > target.dp) {
        target.dp = best + 1;
      }
    }
    fenwick_.reset();
    solve(middle, right);
  }

  std::vector<Point> points_;
  MaxFenwick fenwick_;
};

}

int main() {
  int pairCount;
  while (std::scanf("%d", &pairCount) == 1) {
    std::vector<Point> points(static_cast<std::size_t>(pairCount));
    bool readable = true;
    for (int index = 0; index < pairCount; index++) {
      if (std::scanf("%d %d", &points[index].x, &points[index].y) != 2) {
        readable = false;
        break;
      }
    }
    if (!readable) {
      return 0;
    }
    Solver solver(std::move(points));
    std::printf("%d\n", solver.run());
  }
  return 0;
}
