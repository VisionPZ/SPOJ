#include <algorithm>
#include <cstdio>

namespace {

constexpr int MAX_N = 105;
constexpr int MAX_K = 5;

int marbleCount;
int vanishCount;
int colors[MAX_N];
int memo[MAX_N][MAX_N][MAX_K];

int minimumInserts(int left, int right, int attached) {
  if (left > right) {
    return 0;
  }
  int &cached = memo[left][right][attached];
  if (cached >= 0) {
    return cached;
  }
  int best = std::max(0, vanishCount - attached - 1) +
             minimumInserts(left + 1, right, 0);
  for (int next = left + 1; next <= right; next++) {
    if (colors[next] != colors[left]) {
      continue;
    }
    int middle = minimumInserts(left + 1, next - 1, 0);
    int merged = minimumInserts(next, right,
                                std::min(attached + 1, vanishCount - 1));
    best = std::min(best, middle + merged);
  }
  cached = best;
  return best;
}

}

int main() {
  if (std::scanf("%d %d", &marbleCount, &vanishCount) != 2) {
    return 0;
  }
  for (int index = 0; index < marbleCount; index++) {
    if (std::scanf("%d", &colors[index]) != 1) {
      return 0;
    }
  }
  std::fill(&memo[0][0][0], &memo[0][0][0] + MAX_N * MAX_N * MAX_K, -1);
  std::printf("%d\n", minimumInserts(0, marbleCount - 1, 0));
  return 0;
}
