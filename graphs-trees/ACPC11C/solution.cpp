#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int roomCount;
    if (std::scanf("%d", &roomCount) != 1) return 0;
    std::vector<long long> lengths(roomCount);
    long long total = 0;
    for (int index = 0; index < roomCount; index++) {
      if (std::scanf("%lld", &lengths[index]) != 1) return 0;
      total += lengths[index];
    }
    long long prefix = 0;
    long long best = total * 2;
    for (int index = 0; index < roomCount; index++) {
      long long length = lengths[index];
      long long remaining = total - prefix - length;
      long long candidate = total - length + std::min(prefix, remaining);
      best = std::min(best, candidate);
      prefix += length;
    }
    std::printf("%lld\n", best);
  }
  return 0;
}
