#include <cstdio>
#include <deque>
#include <utility>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int plantCount;
    int gap;
    if (std::scanf("%d %d", &plantCount, &gap) != 2) return 0;
    std::deque<std::pair<int, int>> high;
    std::deque<std::pair<int, int>> low;
    int best = 0;
    int span = gap + 1;
    for (int index = 0; index < plantCount; index++) {
      int height;
      if (std::scanf("%d", &height) != 1) return 0;
      while (!high.empty() && high.back().first <= height) high.pop_back();
      high.push_back({height, index});
      while (!low.empty() && low.back().first >= height) low.pop_back();
      low.push_back({height, index});
      while (high.front().second < index - span) high.pop_front();
      while (low.front().second < index - span) low.pop_front();
      int difference = high.front().first - low.front().first;
      if (difference > best) best = difference;
    }
    std::printf("%d\n", best);
  }
  return 0;
}
