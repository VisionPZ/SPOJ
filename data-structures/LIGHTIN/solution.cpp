#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

long long firstBetter(const std::vector<long long>& height, int earlier, int later) {
  long long gap = height[later] - height[earlier];
  if (gap <= 0) return -1;
  long long distance = later - earlier;
  if (gap * gap > distance) return later;
  long long surplus = distance - gap * gap;
  long long shift = surplus * surplus / (4 * gap * gap) + 1;
  return static_cast<long long>(later) + shift;
}

void solveSide(const std::vector<long long>& height, const std::vector<int>& ceilRoot,
               std::vector<long long>& best) {
  int n = static_cast<int>(height.size());
  std::vector<int> candidate(n);
  std::vector<long long> start(n);
  int head = 0;
  int tail = 0;
  for (int i = 0; i < n; i++) {
    while (tail - head >= 2 && start[head + 1] <= i) head++;
    int chosen = candidate[head];
    best[i] = height[chosen] + ceilRoot[i - chosen];
    long long position;
    while (true) {
      if (tail == head) {
        position = i;
        break;
      }
      int back = candidate[tail - 1];
      long long low = std::max(static_cast<long long>(i), start[tail - 1]);
      position = firstBetter(height, back, i);
      if (position < 0 || position >= n) {
        position = n;
      } else if (position < low) {
        position = low;
      }
      if (position <= start[tail - 1]) {
        tail--;
        continue;
      }
      break;
    }
    candidate[tail] = i;
    start[tail] = position;
    tail++;
  }
}

}

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<long long> height(n);
  for (int i = 0; i < n; i++) {
    if (std::scanf("%lld", &height[i]) != 1) return 0;
  }
  std::vector<int> ceilRoot(n);
  int root = 0;
  for (int d = 0; d < n; d++) {
    while (static_cast<long long>(root) * root < d) root++;
    ceilRoot[d] = root;
  }
  std::vector<long long> left(n);
  std::vector<long long> right(n);
  std::vector<long long> reversed(n);
  solveSide(height, ceilRoot, left);
  for (int i = 0; i < n; i++) reversed[i] = height[n - 1 - i];
  solveSide(reversed, ceilRoot, right);
  for (int i = 0; i < n; i++) {
    long long top = std::max(left[i], right[n - 1 - i]);
    long long need = top - height[i];
    if (need < 0) need = 0;
    std::printf("%lld\n", need);
  }
  return 0;
}
