#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    unsigned long long coins;
    if (std::scanf("%llu", &coins) != 1) return 0;
    std::puts(coins % 3 == 0 ? "Ritu" : "Hemlata");
  }
  return 0;
}
