#include <algorithm>
#include <cstdio>

static const int maxCount = 50005;
static const int maxLevels = 17;

static int heights[maxCount];
static int sparse[maxLevels][maxCount];
static int logarithm[maxCount];

int main() {
  int intervalCount, ballCount;
  if (std::scanf("%d %d", &intervalCount, &ballCount) != 2) return 0;
  for (int index = 1; index <= intervalCount; index++) {
    if (std::scanf("%d", &heights[index]) != 1) return 0;
  }
  for (int index = 1; index <= intervalCount; index++) sparse[0][index] = heights[index];
  for (int level = 1; (1 << level) <= intervalCount; level++) {
    for (int index = 1; index + (1 << level) - 1 <= intervalCount; index++) {
      sparse[level][index] = std::max(sparse[level - 1][index],
                                     sparse[level - 1][index + (1 << (level - 1))]);
    }
  }
  logarithm[1] = 0;
  for (int index = 2; index <= intervalCount; index++) {
    logarithm[index] = logarithm[index / 2] + 1;
  }
  int successful = 0;
  for (int ball = 0; ball < ballCount; ball++) {
    int from, to;
    if (std::scanf("%d %d", &from, &to) != 2) return 0;
    const int left = std::min(from, to);
    const int right = std::max(from, to);
    if (right - left <= 1) {
      successful++;
      continue;
    }
    const int start = left + 1;
    const int end = right - 1;
    const int level = logarithm[end - start + 1];
    const int highest = std::max(sparse[level][start],
                                 sparse[level][end - (1 << level) + 1]);
    if (highest <= heights[from]) successful++;
  }
  std::printf("%d\n", successful);
  return 0;
}
