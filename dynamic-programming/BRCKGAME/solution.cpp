#include <algorithm>
#include <cstdio>

static const int maxCuboids = 100;
static const int negative = -1000000000;

static int height[maxCuboids + 1][3];
static int baseLong[maxCuboids + 1][3];
static int baseShort[maxCuboids + 1][3];
static int tower[maxCuboids + 2][maxCuboids + 2];
static int topHeight[maxCuboids + 1][3];
static int best[maxCuboids + 1][maxCuboids + 1];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int cuboidCount, pileCount;
    if (std::scanf("%d %d", &cuboidCount, &pileCount) != 2) break;
    for (int index = 1; index <= cuboidCount; index++) {
      int sides[3];
      if (std::scanf("%d %d %d", &sides[0], &sides[1], &sides[2]) != 3) return 0;
      for (int orientation = 0; orientation < 3; orientation++) {
        const int up = sides[orientation];
        const int first = sides[(orientation + 1) % 3];
        const int second = sides[(orientation + 2) % 3];
        height[index][orientation] = up;
        baseLong[index][orientation] = std::max(first, second);
        baseShort[index][orientation] = std::min(first, second);
      }
    }
    for (int start = 1; start <= cuboidCount; start++) {
      for (int index = start; index <= cuboidCount; index++) {
        for (int orientation = 0; orientation < 3; orientation++) {
          int below = 0;
          for (int earlier = start; earlier < index; earlier++) {
            for (int other = 0; other < 3; other++) {
              if (topHeight[earlier][other] > below &&
                  baseLong[earlier][other] >= baseLong[index][orientation] &&
                  baseShort[earlier][other] >= baseShort[index][orientation]) {
                below = topHeight[earlier][other];
              }
            }
          }
          topHeight[index][orientation] = height[index][orientation] + below;
        }
      }
      int running = negative;
      for (int end = start; end <= cuboidCount; end++) {
        for (int orientation = 0; orientation < 3; orientation++) {
          running = std::max(running, topHeight[end][orientation]);
        }
        tower[start][end] = running;
      }
    }
    for (int index = 0; index <= cuboidCount; index++) best[0][index] = 0;
    for (int piles = 1; piles <= pileCount; piles++) {
      for (int index = 0; index <= cuboidCount; index++) best[piles][index] = negative;
      for (int end = piles; end <= cuboidCount; end++) {
        for (int split = piles - 1; split < end; split++) {
          if (best[piles - 1][split] == negative) continue;
          best[piles][end] = std::max(best[piles][end],
                                      best[piles - 1][split] + tower[split + 1][end]);
        }
      }
    }
    int answer = 0;
    for (int index = 0; index <= cuboidCount; index++) {
      answer = std::max(answer, best[pileCount][index]);
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
