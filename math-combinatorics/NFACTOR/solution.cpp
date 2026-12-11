#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  const int limit = 1000000;
  static unsigned char omega[limit + 1];
  static bool composite[limit + 1];
  for (int value = 2; value <= limit; value++) {
    if (composite[value]) continue;
    for (int multiple = value; multiple <= limit; multiple += value) {
      omega[multiple]++;
      if (multiple != value) composite[multiple] = true;
    }
  }
  std::vector<std::vector<int>> positions(11);
  for (int value = 1; value <= limit; value++) {
    if (omega[value] <= 10) positions[omega[value]].push_back(value);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int first, second, wanted;
    if (std::scanf("%d %d %d", &first, &second, &wanted) != 3) return 0;
    const std::vector<int> &list = positions[wanted];
    std::printf("%d\n", static_cast<int>(
        std::upper_bound(list.begin(), list.end(), second) -
        std::lower_bound(list.begin(), list.end(), first)));
  }
  return 0;
}
