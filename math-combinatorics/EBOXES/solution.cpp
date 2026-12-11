#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long initial, perBox, rounds, empty;
    if (std::scanf("%lld %lld %lld %lld", &initial, &perBox, &rounds, &empty) != 4) return 0;
    const long long filled = (empty - initial) / (perBox - 1);
    std::printf("%lld\n", initial + perBox * filled);
  }
  return 0;
}
