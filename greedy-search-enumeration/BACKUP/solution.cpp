#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    int officeCount;
    int cableCount;
    if (std::scanf("%d %d", &officeCount, &cableCount) != 2) return 1;
    std::vector<long long> position(officeCount);
    for (int index = 0; index < officeCount; index++) {
      if (std::scanf("%lld", &position[index]) != 1) return 1;
    }
    int gapCount = officeCount - 1;
    const long long INF = 4000000000000000000LL;
    std::vector<long long> value(gapCount + 2, INF);
    std::vector<int> previous(gapCount + 2);
    std::vector<int> following(gapCount + 2);
    std::vector<char> removed(gapCount + 2, 0);
    for (int index = 1; index <= gapCount; index++) {
      value[index] = position[index] - position[index - 1];
    }
    for (int index = 0; index <= gapCount + 1; index++) {
      previous[index] = index - 1;
      following[index] = index + 1;
    }
    previous[0] = 0;
    following[gapCount + 1] = gapCount + 1;
    using Entry = std::pair<long long, int>;
    std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> queue;
    for (int index = 1; index <= gapCount; index++) {
      queue.push(Entry(value[index], index));
    }
    long long total = 0;
    for (int step = 0; step < cableCount; step++) {
      while (removed[queue.top().second]) queue.pop();
      Entry best = queue.top();
      queue.pop();
      total += best.first;
      int index = best.second;
      int left = previous[index];
      int right = following[index];
      value[index] = value[left] + value[right] - best.first;
      if (value[index] > INF) value[index] = INF;
      removed[left] = 1;
      removed[right] = 1;
      previous[index] = previous[left];
      following[previous[index]] = index;
      following[index] = following[right];
      previous[following[index]] = index;
      queue.push(Entry(value[index], index));
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
