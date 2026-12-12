#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
    while (value > 0 && value % 2 == 0) value /= 2;
    std::printf("Case %d: %lld\n", index, value);
  }
  return 0;
}
