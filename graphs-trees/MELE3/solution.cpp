#include <climits>
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

int main() {
  int floorCount, elevatorCount;
  if (std::scanf("%d %d", &floorCount, &elevatorCount) != 2) return 0;
  std::vector<int> lower(elevatorCount), upper(elevatorCount);
  std::vector<std::vector<int>> incident(floorCount + 1);
  for (int index = 0; index < elevatorCount; index++) {
    if (std::scanf("%d %d", &lower[index], &upper[index]) != 2) return 0;
    incident[lower[index]].push_back(index);
    incident[upper[index]].push_back(index);
  }
  const long long kInfinity = LLONG_MAX / 4;
  std::vector<long long> best(floorCount + 1, kInfinity);
  using Entry = std::pair<long long, int>;
  std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> pending;
  best[1] = 0;
  pending.push({0, 1});
  while (!pending.empty()) {
    Entry current = pending.top();
    pending.pop();
    long long when = current.first;
    int floor = current.second;
    if (when != best[floor]) continue;
    if (floor == floorCount) break;
    for (int elevator : incident[floor]) {
      long long span = upper[elevator] - lower[elevator];
      long long period = 10 * span;
      long long phase = lower[elevator] == floor ? 0 : 5 * span;
      long long wait = ((phase - when) % period + period) % period;
      int target = lower[elevator] == floor ? upper[elevator] : lower[elevator];
      long long arrival = when + wait + 5 * span;
      if (arrival < best[target]) {
        best[target] = arrival;
        pending.push({arrival, target});
      }
    }
  }
  std::printf("%lld\n", best[floorCount]);
  return 0;
}
