#include <cstdio>

int main() {
  int dataSets;
  if (std::scanf("%d", &dataSets) != 1) return 0;
  static int reachable[51][1001];
  for (int balls = 1; balls <= 50; balls++) {
    for (int drops = 1; drops <= 1000; drops++) {
      int value = reachable[balls][drops - 1] + reachable[balls - 1][drops - 1] + 1;
      reachable[balls][drops] = value > 1000 ? 1000 : value;
    }
  }
  for (int dataSet = 0; dataSet < dataSets; dataSet++) {
    int number, balls, floors;
    if (std::scanf("%d %d %d", &number, &balls, &floors) != 3) return 0;
    int drops = 1;
    while (reachable[balls][drops] < floors) drops++;
    std::printf("%d %d\n", number, drops);
  }
  return 0;
}
