#include <algorithm>
#include <cstdio>

int main() {
  int pointCount;
  int dims;
  if (std::scanf("%d %d", &pointCount, &dims) != 2) return 0;
  const int maskCount = 1 << dims;
  long long highest[64];
  long long lowest[64];
  std::fill(highest, highest + maskCount, -(1LL << 60));
  std::fill(lowest, lowest + maskCount, 1LL << 60);
  for (int index = 0; index < pointCount; index++) {
    long long coords[6];
    for (int axis = 0; axis < dims; axis++) {
      if (std::scanf("%lld", &coords[axis]) != 1) return 0;
    }
    for (int mask = 0; mask < maskCount; mask++) {
      long long value = 0;
      for (int axis = 0; axis < dims; axis++) {
        value += ((mask >> axis) & 1) ? coords[axis] : -coords[axis];
      }
      highest[mask] = std::max(highest[mask], value);
      lowest[mask] = std::min(lowest[mask], value);
    }
  }
  long long best = 0;
  for (int mask = 0; mask < maskCount; mask++) {
    best = std::max(best, highest[mask] - lowest[mask]);
  }
  std::printf("%lld\n", best);
  return 0;
}
