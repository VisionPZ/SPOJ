#include <cstdio>

int main() {
  const int maxSteps = 14;
  const int span = 2 * maxSteps + 1;
  const int center = maxSteps;
  const int stepX[6] = {1, 0, 1, -1, 0, -1};
  const int stepY[6] = {0, 1, 1, 0, -1, -1};
  long long current[29][29] = {};
  long long following[29][29] = {};
  long long closedWalks[maxSteps + 1] = {};
  current[center][center] = 1;
  closedWalks[0] = 1;
  for (int step = 1; step <= maxSteps; step++) {
    for (int x = 0; x < span; x++) {
      for (int y = 0; y < span; y++) {
        following[x][y] = 0;
      }
    }
    for (int x = 0; x < span; x++) {
      for (int y = 0; y < span; y++) {
        long long ways = current[x][y];
        if (ways == 0) {
          continue;
        }
        for (int direction = 0; direction < 6; direction++) {
          int nextX = x + stepX[direction];
          int nextY = y + stepY[direction];
          if (nextX >= 0 && nextX < span && nextY >= 0 && nextY < span) {
            following[nextX][nextY] += ways;
          }
        }
      }
    }
    for (int x = 0; x < span; x++) {
      for (int y = 0; y < span; y++) {
        current[x][y] = following[x][y];
      }
    }
    closedWalks[step] = current[center][center];
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  while (caseCount-- > 0) {
    int steps;
    if (std::scanf("%d", &steps) != 1) {
      return 0;
    }
    if (steps < 0 || steps > maxSteps) {
      return 0;
    }
    std::printf("%lld\n", closedWalks[steps]);
  }
  return 0;
}
