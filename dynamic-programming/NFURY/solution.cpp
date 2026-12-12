#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> areas(caseCount > 0 ? caseCount : 0);
  int largest = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &areas[index]) != 1) return 0;
    largest = std::max(largest, areas[index]);
  }
  std::vector<int> pieces(largest + 1, 0);
  for (int area = 1; area <= largest; area++) {
    pieces[area] = area;
    for (int side = 1; side * side <= area; side++) {
      pieces[area] = std::min(pieces[area], pieces[area - side * side] + 1);
    }
  }
  for (int area : areas) std::printf("%d\n", pieces[area]);
  return 0;
}
