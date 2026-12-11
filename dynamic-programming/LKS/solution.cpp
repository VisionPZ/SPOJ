#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int capacity, itemCount;
  if (std::scanf("%d %d", &capacity, &itemCount) != 2) return 0;
  std::vector<int> best(capacity + 1, 0);
  int reachable = 0;
  for (int index = 0; index < itemCount; index++) {
    int value, weight;
    if (std::scanf("%d %d", &value, &weight) != 2) return 0;
    if (weight > capacity) continue;
    reachable = std::min(capacity, reachable + weight);
    for (int current = reachable; current >= weight; current--) {
      const int candidate = best[current - weight] + value;
      if (candidate > best[current]) best[current] = candidate;
    }
  }
  int answer = 0;
  for (int current = 0; current <= capacity; current++) {
    if (best[current] > answer) answer = best[current];
  }
  std::printf("%d\n", answer);
  return 0;
}
