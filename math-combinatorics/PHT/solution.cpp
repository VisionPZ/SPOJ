#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    long long walls;
    if (std::scanf("%lld", &walls) != 1) return 0;
    long long target = walls + 1;
    long long root = static_cast<long long>(std::sqrt(static_cast<long double>(target)));
    while (root * root > target) root--;
    while ((root + 1) * (root + 1) <= target) root++;
    std::printf("Case %d: %lld\n", index, root - 1);
  }
  return 0;
}
