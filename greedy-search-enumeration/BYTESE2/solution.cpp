#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int recordCount;
    if (std::scanf("%d", &recordCount) != 1) return 0;
    std::vector<std::pair<int, int>> events;
    events.reserve(recordCount * 2);
    for (int index = 0; index < recordCount; index++) {
      int enter, leave;
      if (std::scanf("%d %d", &enter, &leave) != 2) return 0;
      events.push_back({enter, 1});
      events.push_back({leave, -1});
    }
    std::sort(events.begin(), events.end());
    int current = 0;
    int best = 0;
    for (const auto &event : events) {
      current += event.second;
      best = std::max(best, current);
    }
    std::printf("%d\n", best);
  }
  return 0;
}
