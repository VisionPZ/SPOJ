#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    long long target;
    if (std::scanf("%lld", &target) != 1) return 0;
    while (target > 5 && target % 2 == 1) target = (target + 3) / 4;
    std::printf("%s\n", target == 3 ? "Ivica" : "Marica");
  }
  return 0;
}
