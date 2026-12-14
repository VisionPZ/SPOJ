#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    int level;
    if (std::scanf("%d", &level) != 1) return 0;
    long long k = level;
    long long pyramids = k * (2 * k * k + 1) / 3;
    long long tringus = 2 * k * (k - 1);
    std::printf("Pyramid E. Nro# %d: %lld\n", index, pyramids + tringus);
    std::printf("Tringus: %lld\n", tringus);
  }
  return 0;
}
