#include <algorithm>
#include <cstdio>
#include <vector>

struct Road {
  int east;
  int west;
};

static bool roadLess(const Road &first, const Road &second) {
  if (first.east != second.east) return first.east < second.east;
  return first.west < second.west;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<Road> roads;
  std::vector<int> tree;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int eastCities;
    int westCities;
    int roadCount;
    if (std::scanf("%d %d %d", &eastCities, &westCities, &roadCount) != 3) return 0;
    roads.resize(roadCount);
    for (int index = 0; index < roadCount; index++) {
      if (std::scanf("%d %d", &roads[index].east, &roads[index].west) != 2) return 0;
    }
    std::sort(roads.begin(), roads.end(), roadLess);
    tree.assign(westCities + 1, 0);
    long long crossings = 0;
    for (int index = 0; index < roadCount; index++) {
      const int west = roads[index].west;
      int notGreater = 0;
      for (int cursor = west; cursor > 0; cursor -= cursor & -cursor) {
        notGreater += tree[cursor];
      }
      crossings += index - notGreater;
      for (int cursor = west; cursor <= westCities; cursor += cursor & -cursor) {
        tree[cursor]++;
      }
    }
    std::printf("Test case %d: %lld\n", caseIndex, crossings);
  }
  return 0;
}
