#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int disks;
    if (std::scanf("%d", &disks) != 1) return 0;
    unsigned long long power = 1;
    for (int index = 0; index < disks; index++) power *= 3;
    std::printf("%llu\n", power - 1);
  }
  return 0;
}
