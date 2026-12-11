#include <algorithm>
#include <cstdio>
#include <numeric>
#include <vector>

int main() {
  int treeCount;
  if (std::scanf("%d", &treeCount) != 1) return 0;
  std::vector<long long> positions(treeCount);
  for (int index = 0; index < treeCount; index++) {
    if (std::scanf("%lld", &positions[index]) != 1) return 0;
  }
  std::sort(positions.begin(), positions.end());
  long long spacing = 0;
  for (int index = 1; index < treeCount; index++) {
    spacing = std::gcd(spacing, positions[index] - positions[index - 1]);
  }
  long long planted = 0;
  for (int index = 1; index < treeCount; index++) {
    planted += (positions[index] - positions[index - 1]) / spacing - 1;
  }
  std::printf("%lld\n", planted);
  return 0;
}
