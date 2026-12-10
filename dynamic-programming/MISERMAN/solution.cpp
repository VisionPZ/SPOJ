#include <algorithm>
#include <cstdio>

static const int maxSide = 100;
static const int infinite = 1000000000;

int main() {
  int cityCount, busCount;
  if (std::scanf("%d %d", &cityCount, &busCount) != 2) return 0;
  static int fare[maxSide][maxSide];
  static int best[maxSide][maxSide];
  for (int city = 0; city < cityCount; city++) {
    for (int bus = 0; bus < busCount; bus++) {
      if (std::scanf("%d", &fare[city][bus]) != 1) return 0;
    }
  }
  for (int bus = 0; bus < busCount; bus++) best[0][bus] = fare[0][bus];
  for (int city = 1; city < cityCount; city++) {
    for (int bus = 0; bus < busCount; bus++) {
      int previous = best[city - 1][bus];
      if (bus > 0) previous = std::min(previous, best[city - 1][bus - 1]);
      if (bus + 1 < busCount) previous = std::min(previous, best[city - 1][bus + 1]);
      best[city][bus] = fare[city][bus] + previous;
    }
  }
  int answer = infinite;
  for (int bus = 0; bus < busCount; bus++) answer = std::min(answer, best[cityCount - 1][bus]);
  std::printf("%d\n", answer);
  return 0;
}
