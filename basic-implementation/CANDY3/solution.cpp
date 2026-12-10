#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int children;
    if (std::scanf("%d", &children) != 1) return 0;
    __int128 total = 0;
    for (int index = 0; index < children; index++) {
      unsigned long long candies;
      if (std::scanf("%llu", &candies) != 1) return 0;
      total += candies;
    }
    const bool dividable = children > 0 && total % children == 0;
    std::printf("%s\n", dividable ? "YES" : "NO");
  }
  return 0;
}
