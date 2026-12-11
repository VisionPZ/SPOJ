#include <cstdio>

int ranks[50];

long long prataCountIn(long long minutes, int cookCount) {
  long long total = 0;
  for (int index = 0; index < cookCount; index++) {
    long long rank = ranks[index];
    long long low = 0;
    long long high = 2000;
    while (low < high) {
      long long middle = (low + high + 1) / 2;
      if (rank * middle * (middle + 1) / 2 <= minutes) {
        low = middle;
      } else {
        high = middle - 1;
      }
    }
    total += low;
  }
  return total;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int prataCount;
    int cookCount;
    if (std::scanf("%d", &prataCount) != 1) return 0;
    if (std::scanf("%d", &cookCount) != 1) return 0;
    int fastestRank = 8;
    for (int index = 0; index < cookCount; index++) {
      if (std::scanf("%d", &ranks[index]) != 1) return 0;
      if (ranks[index] < fastestRank) fastestRank = ranks[index];
    }
    long long low = 0;
    long long high =
        (long long)fastestRank * prataCount * (prataCount + 1) / 2;
    while (low < high) {
      long long middle = (low + high) / 2;
      if (prataCountIn(middle, cookCount) >= prataCount) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%lld\n", low);
  }
  return 0;
}
