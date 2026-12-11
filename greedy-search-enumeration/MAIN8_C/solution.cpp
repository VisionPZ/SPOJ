#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int boxCount;
    long long students;
    if (std::scanf("%d %lld", &boxCount, &students) != 2) return 0;
    std::vector<long long> candies(boxCount);
    long long highest = 0;
    for (int index = 0; index < boxCount; index++) {
      if (std::scanf("%lld", &candies[index]) != 1) return 0;
      highest = std::max(highest, candies[index]);
    }
    long long low = 0;
    long long high = highest;
    while (low < high) {
      const long long middle = (low + high + 1) / 2;
      long long pieces = 0;
      for (const long long box : candies) pieces += box / middle;
      if (pieces >= students) {
        low = middle;
      } else {
        high = middle - 1;
      }
    }
    std::printf("%lld\n", low);
  }
  return 0;
}
