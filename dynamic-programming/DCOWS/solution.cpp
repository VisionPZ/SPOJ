#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>

int main() {
  int bulls = 0;
  int cows = 0;
  if (std::scanf("%d %d", &bulls, &cows) != 2) return 0;
  std::vector<long long> bullHeights(bulls);
  std::vector<long long> cowHeights(cows);
  for (int index = 0; index < bulls; index++) {
    if (std::scanf("%lld", &bullHeights[index]) != 1) return 0;
  }
  for (int index = 0; index < cows; index++) {
    if (std::scanf("%lld", &cowHeights[index]) != 1) return 0;
  }
  std::sort(bullHeights.begin(), bullHeights.end());
  std::sort(cowHeights.begin(), cowHeights.end());
  const long long unreachable = 1LL << 60;
  std::vector<long long> previous(cows + 1, 0);
  std::vector<long long> current(cows + 1, unreachable);
  for (int bull = 1; bull <= bulls; bull++) {
    std::fill(current.begin(), current.end(), unreachable);
    for (int cow = 1; cow <= cows; cow++) {
      current[cow] = current[cow - 1];
      if (previous[cow - 1] != unreachable) {
        long long candidate =
            previous[cow - 1] +
            std::llabs(bullHeights[bull - 1] - cowHeights[cow - 1]);
        if (candidate < current[cow]) current[cow] = candidate;
      }
    }
    std::swap(previous, current);
  }
  std::printf("%lld\n", previous[cows]);
  return 0;
}
